from collections.abc import Callable
from decimal import Decimal
import json
import os
from typing import Any

from dotenv import load_dotenv
from openrouter import OpenRouter
import pandas as pd

from src.metrics import (
    clientes_unicos,
    pedidos_concluidos,
    produtos_vendidos,
    receita_por_mes,
    receita_total,
    taxa_cancelamento,
    ticket_medio,
    total_pedidos,
)

DEFAULT_MODEL = "openrouter/free"
MAX_TOOL_ROUNDS = 3

TOOLS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "sales_summary",
            "description": "Retorna os principais indicadores consolidados das vendas.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "monthly_revenue",
            "description": "Retorna a receita de pedidos concluídos agrupada por mês.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "cancellation_rate",
            "description": "Retorna a taxa de cancelamento dos pedidos, em percentual.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
]


def execute_tool(name: str, df: pd.DataFrame) -> dict[str, object]:
    tools: dict[str, Callable[[], dict[str, object]]] = {
        "sales_summary": lambda: {
            "pedidos_concluidos": len(pedidos_concluidos(df)),
            "receita_total": receita_total(df),
            "total_pedidos": total_pedidos(df),
            "produtos_vendidos": produtos_vendidos(df),
            "clientes_unicos": clientes_unicos(df),
            "ticket_medio": ticket_medio(df),
        },
        "monthly_revenue": lambda: {
            "receita_mensal": receita_por_mes(df).to_dict(orient="records")
        },
        "cancellation_rate": lambda: {
            "taxa_cancelamento": taxa_cancelamento(df)
        },
    }
    tool = tools.get(name)
    return tool() if tool else {"error": f"Ferramenta desconhecida: {name}"}


def _parse_tool_arguments(raw_args: Any) -> bool:
    if raw_args is None:
        return True
    if isinstance(raw_args, dict):
        return True
    if isinstance(raw_args, str):
        try:
            json.loads(raw_args)
            return True
        except json.JSONDecodeError:
            return False
    return False


def run_agent(client: OpenRouter, question: str, df: pd.DataFrame) -> str:
    messages: list[dict[str, Any]] = [
        {
            "role": "system",
            "content": (
                "Você é um agente de análise de vendas. Responda em português do Brasil, "
                "sem inventar dados. Use as ferramentas quando precisar de dados; elas são "
                "a única fonte permitida."
            ),
        },
        {"role": "user", "content": question},
    ]
    model = os.getenv("OPENROUTER_MODEL") or DEFAULT_MODEL

    for _ in range(MAX_TOOL_ROUNDS):
        response = client.chat.send(
            model=model,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
        )
        message = response.choices[0].message
        tool_calls = message.tool_calls or []
        if not tool_calls:
            return (
                message.content
                if isinstance(message.content, str)
                else "O modelo não retornou uma resposta válida."
            )

        messages.append(message.model_dump(exclude_none=True))
        for tool_call in tool_calls:
            raw_args = getattr(tool_call.function, "arguments", None)
            if not _parse_tool_arguments(raw_args):
                result: dict[str, object] = {"erro": "Argumentos inválidos para a ferramenta."}
            else:
                result = execute_tool(tool_call.function.name, df)

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(
                        result,
                        ensure_ascii=False,
                        default=_json_default,
                    ),
                }
            )

    return "Não foi possível concluir a análise no número permitido de consultas."


def build_data_context(df: pd.DataFrame) -> dict[str, object]:
    receita_mes = receita_por_mes(df).to_dict(orient="records")
    return {
        "total_pedidos": total_pedidos(df),
        "pedidos_concluidos": len(pedidos_concluidos(df)),
        "produtos_vendidos": produtos_vendidos(df),
        "clientes_unicos": clientes_unicos(df),
        "ticket_medio": ticket_medio(df),
        "taxa_cancelamento": taxa_cancelamento(df),
        "receita_total": receita_total(df),
        "receita_por_mes": receita_mes,
    }


def build_prompt(question: str, data_context: dict[str, object]) -> str:
    data = json.dumps(data_context, ensure_ascii=False, default=_json_default)
    return (
        "Você é um assistente de análise de vendas. Responda em português do Brasil, "
        "com clareza e sem inventar dados. Use somente as métricas calculadas abaixo. "
        "Se os dados não forem suficientes para responder, informe isso.\n\n"
        f"Pergunta: {question}\n"
        f"Métricas calculadas: {data}"
    )


def ask_openrouter(question: str, df: pd.DataFrame) -> str:
    load_dotenv()
    api_key = os.getenv("OPENROUTER_API_KEY")

    if not api_key:
        return "Defina OPENROUTER_API_KEY para conversar com os dados."

    model = os.getenv("OPENROUTER_MODEL") or DEFAULT_MODEL
    try:
        with OpenRouter(api_key=api_key) as client:
            response = client.chat.send(
                model=model,
                messages=[
                    {
                        "role": "user",
                        "content": build_prompt(
                            question,
                            build_data_context(df),
                        ),
                    }
                ],
            )

        content = response.choices[0].message.content
        if isinstance(content, str):
            return content
        return "O modelo não retornou uma resposta válida. Tente novamente."
    except Exception as exc:
        print(exc)
        return "Não foi possível se conectar ao OpenRouter. Tente novamente."


def _json_default(value: object) -> str:
    if isinstance(value, Decimal):
        return str(value)
    raise TypeError(f"Unsupported value: {type(value).__name__}")
