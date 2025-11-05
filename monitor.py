#!/usr/bin/env python3
import boto3
import requests
import yaml
import time
from datetime import datetime
from logger import log_event

# Carregar configuração
with open("config.yaml", "r", encoding="utf-8") as f:
    config = yaml.safe_load(f)

# Clientes
cloudwatch = boto3.client('cloudwatch', region_name=config['aws']['region'])
session = requests.Session()

# Função para obter métrica
def get_metric(instance_id, metric_name, namespace="AWS/EC2"):
    response = cloudwatch.get_metric_statistics(
        Namespace=namespace,
        MetricName=metric_name,
        Dimensions=[{'Name': 'InstanceId', 'Value': instance_id}],
        StartTime=datetime.utcnow() - timedelta(seconds=config['metrics']['cpu']['period']),
        EndTime=datetime.utcnow(),
        Period=config['metrics']['cpu']['period'],
        Statistics=[config['metrics']['cpu']['statistic']]
    )
    datapoints = response['Datapoints']
    if not datapoints:
        return None
    # Último ponto
    return sorted(datapoints, key=lambda x: x['Timestamp'])[-1][config['metrics']['cpu']['statistic']]

# Enviar alerta Telegram
def send_telegram(message):
    url = f"https://api.telegram.org/bot{config['telegram']['bot_token']}/sendMessage"
    payload = {
        "chat_id": config['telegram']['chat_id'],
        "text": message,
        "parse_mode": "HTML"
    }
    try:
        session.post(url, data=payload, timeout=10)
    except Exception as e:
        print(f"[ERRO] Falha ao enviar Telegram: {e}")

# Verificar instâncias
def check_instances():
    for inst in config['aws']['instances']:
        instance_id = inst['instance_id']
        name = inst['name']

        cpu_usage = get_metric(instance_id, "CPUUtilization")
        alert_triggered = False
        message = ""

        if cpu_usage is not None and cpu_usage > config['metrics']['cpu']['threshold']:
            alert_triggered = True
            message = (
                f"🚨 <b>Alerta CloudWatch</b>\n"
                f"Instância: <code>{name}</code> ({instance_id})\n"
                f"CPU: <b>{cpu_usage:.1f}%</b> (limite: {config['metrics']['cpu']['threshold']}%)\n"
                f"Ação recomendada: revisar workload ou escalar instância.\n"
                f"<i>{datetime.now().strftime('%d/%m/%Y %H:%M:%S')}</i>"
            )

        # Log do evento
        log_event({
            "instance_id": instance_id,
            "instance_name": name,
            "cpu_usage": round(cpu_usage, 2) if cpu_usage else None,
            "threshold": config['metrics']['cpu']['threshold'],
            "alert_sent": alert_triggered
        })

        if alert_triggered:
            send_telegram(message)
            print(f"[ALERTA] {name} - CPU {cpu_usage:.1f}%")

# Loop principal
if __name__ == "__main__":
    print(f"[{datetime.now()}] Iniciando monitoramento a cada {config['schedule']['interval_minutes']} min...")
    while True:
        try:
            check_instances()
        except Exception as e:
            error_msg = f"[ERRO CRÍTICO] {e}"
            print(error_msg)
            log_event({"error": str(e)})
            send_telegram(f"⚠️ <b>Erro no Monitor</b>\n{error_msg}")
        
        time.sleep(config['schedule']['interval_minutes'] * 60)