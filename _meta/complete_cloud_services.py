"""Complete cloud-specific integration gaps; does not duplicate broker/OCI theory."""
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'DevOps/Облачные сервисы и модели (XaaS)/4. Специализированные XaaS-сервисы'
REPORT=ROOT/'_meta/changes/cloud-2026-12-27.json'

def main():
    r=json.loads(REPORT.read_text(encoding='utf-8'))
    assert 'additional_service_topics' not in r
    groups={
      '8. Managed-брокеры и события':[
       'Модель сервиса, IAM, сеть и границы гарантий доставки',
       'Amazon SQS и SNS', 'Azure Service Bus и Event Grid',
       'Google Cloud Pub-Sub', 'Yandex Message Queue и EventRouter',
       'Managed Kafka и RabbitMQ — границы эксплуатации',
       'Квоты, стоимость, миграция и восстановление потребления'],
      '3. Сетевые сервисы/7. API Gateway и управление API':[
       'API Gateway, Load Balancer и WAF — границы ответственности',
       'Amazon API Gateway','Azure API Management','Google Cloud API Gateway','Yandex API Gateway'],
      '9. Облачные реестры и интеграция CI-CD':[
       'Amazon ECR','Azure Container Registry','Google Artifact Registry',
       'Yandex Container Registry','IAM, CI-CD Federation и доставка артефактов']}
    paths=[BASE/folder/f'{i}. {title}.md' for folder,titles in groups.items() for i,title in enumerate(titles,1)]
    for p in paths:
        assert p.resolve().is_relative_to(ROOT) and len(str(p.resolve()))<=290
        assert not p.exists(),p
    for p in paths:
        p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b'')
    r['additional_service_topics']=['Synced/'+p.relative_to(ROOT).as_posix() for p in paths]
    r['new_topic_files']+=len(paths)
    r['final_files']=len(list((ROOT/'DevOps/Облачные сервисы и модели (XaaS)').rglob('*.md')))
    r['boundaries']['managed_messaging']='Cloud service IAM, network, quotas and operations; broker internals remain in the broker section.'
    r['boundaries']['registries']='Cloud registry integration and workload identity; OCI, image builds and generic CI-CD remain in their canonical sections.'
    REPORT.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Additional topics:',len(paths),'Final section files:',r['final_files'])
if __name__=='__main__':main()
