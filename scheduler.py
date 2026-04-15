"""
Exemplo de Agendamento de Tarefas com Claude Rotinas
====================================================

Este arquivo demonstra os 3 tipos de gatilhos disponíveis na
interface de Rotinas do Claude.ai:

  1. Agendamento  → cron recorrente (ex.: todo dia às 9h)
  2. Evento GitHub → webhook disparado por PR, push, issue etc.
  3. API          → requisição POST enviada pelo seu próprio código

Execute cada seção individualmente para ver o comportamento.
"""

import json
import time
import hmac
import hashlib
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread


# ---------------------------------------------------------------------------
# 1. GATILHO: AGENDAMENTO (Cron)
# ---------------------------------------------------------------------------
# O Claude executa a tarefa automaticamente no horário definido.
# Equivalente cron:  "0 9 * * 1-5"  → seg–sex às 09:00

CRON_SCHEDULE = "0 9 * * 1-5"   # seg–sex às 09:00


def tarefa_revisao_diaria():
    """Tarefa executada automaticamente pelo agendamento."""
    agora = datetime.now().strftime("%Y-%m-%d %H:%M")
    print(f"[{agora}] Iniciando revisão diária de código...")

    relatorio = {
        "data": agora,
        "status": "ok",
        "itens_verificados": [
            "testes automatizados",
            "cobertura de código",
            "alertas de segurança",
            "dependências desatualizadas",
        ],
    }

    print(json.dumps(relatorio, indent=2, ensure_ascii=False))
    return relatorio


# ---------------------------------------------------------------------------
# 2. GATILHO: EVENTO DO GITHUB (Webhook)
# ---------------------------------------------------------------------------
# O Claude reage a eventos do repositório: push, pull_request, issues etc.
# Configure o webhook no GitHub → Settings → Webhooks.

WEBHOOK_SECRET = "meu_segredo_super_secreto"  # mesmo valor no GitHub


def verificar_assinatura(payload_bytes: bytes, assinatura_recebida: str) -> bool:
    """Valida a assinatura HMAC-SHA256 enviada pelo GitHub."""
    esperada = "sha256=" + hmac.new(
        WEBHOOK_SECRET.encode(), payload_bytes, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(esperada, assinatura_recebida)


def processar_evento_github(evento: str, payload: dict):
    """Processa o evento recebido do GitHub."""
    print(f"\n[GitHub] Evento recebido: {evento}")

    if evento == "pull_request" and payload.get("action") == "opened":
        pr = payload.get("pull_request", {})
        print(f"  → Novo PR #{pr.get('number')}: {pr.get('title')}")
        print("  → Executando revisão automática de código...")
        # Aqui o Claude pode chamar ferramentas de análise, postar comentários etc.

    elif evento == "push":
        commits = payload.get("commits", [])
        print(f"  → {len(commits)} commit(s) recebido(s) no branch {payload.get('ref')}")
        print("  → Disparando pipeline de testes...")

    elif evento == "issues" and payload.get("action") == "opened":
        issue = payload.get("issue", {})
        print(f"  → Nova issue #{issue.get('number')}: {issue.get('title')}")
        print("  → Triando e rotulando automaticamente...")

    else:
        print(f"  → Evento '{evento}' ignorado (não mapeado).")


class WebhookHandler(BaseHTTPRequestHandler):
    """Servidor HTTP simples para receber webhooks do GitHub."""

    def do_POST(self):
        tamanho = int(self.headers.get("Content-Length", 0))
        corpo = self.read(tamanho)
        assinatura = self.headers.get("X-Hub-Signature-256", "")

        if not verificar_assinatura(corpo, assinatura):
            self.send_response(401)
            self.end_headers()
            return

        evento = self.headers.get("X-GitHub-Event", "ping")
        payload = json.loads(corpo)
        processar_evento_github(evento, payload)

        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

    def log_message(self, *args):
        pass  # silencia logs do servidor


# ---------------------------------------------------------------------------
# 3. GATILHO: API (requisição POST)
# ---------------------------------------------------------------------------
# Você dispara a rotina enviando um POST para o endpoint do Claude.
# Útil para integrar com n8n, Zapier, scripts próprios etc.

API_ENDPOINT = "https://api.claude.ai/v1/routines/{routine_id}/trigger"  # exemplo
API_TOKEN = "SEU_TOKEN_AQUI"


def disparar_via_api(nome_tarefa: str, parametros: dict):
    """
    Simula o disparo de uma rotina via API.

    Na prática, você faria:
        import httpx
        httpx.post(API_ENDPOINT, headers={"Authorization": f"Bearer {API_TOKEN}"},
                   json={"task": nome_tarefa, **parametros})
    """
    print(f"\n[API] Disparando tarefa: {nome_tarefa}")
    print(f"  Parâmetros: {json.dumps(parametros, ensure_ascii=False)}")

    # Simula a execução da tarefa
    resultado = {
        "tarefa": nome_tarefa,
        "status": "executando",
        "timestamp": datetime.now().isoformat(),
        "parametros": parametros,
    }
    print(f"  Resultado: {json.dumps(resultado, indent=2, ensure_ascii=False)}")
    return resultado


# ---------------------------------------------------------------------------
# Demonstração dos 3 gatilhos
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 60)
    print("EXEMPLO 1 — Agendamento (Cron)")
    print(f"Agenda configurada: {CRON_SCHEDULE}")
    print("Simulando execução agendada...")
    tarefa_revisao_diaria()

    print("\n" + "=" * 60)
    print("EXEMPLO 2 — Evento do GitHub (Webhook)")
    evento_simulado = "pull_request"
    payload_simulado = {
        "action": "opened",
        "pull_request": {
            "number": 42,
            "title": "feat: adiciona suporte a dark mode",
        },
    }
    processar_evento_github(evento_simulado, payload_simulado)

    print("\n" + "=" * 60)
    print("EXEMPLO 3 — Disparo via API")
    disparar_via_api(
        nome_tarefa="gerar_relatorio_semanal",
        parametros={
            "repositorio": "meu-projeto",
            "periodo": "ultima_semana",
            "formato": "markdown",
        },
    )

    print("\n" + "=" * 60)
    print("Todos os exemplos concluídos!")
