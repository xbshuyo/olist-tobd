"""Автономная страница. В HTML нет идентификаторов и исходных текстов."""
import json
from pathlib import Path
import pandas as pd

def build(f, people, target):
    x = f.copy()
    x['segment'] = x.customer_unique_id.map(people.segment).astype('Int64').astype('string')
    x['timing'] = x.late.map({0:'В срок',1:'Позже срока'})
    x['weather'] = x.rain.map({0:'До 1 мм',1:'От 1 мм'})
    x['payment'] = x.method.map({'credit_card':'Кредитная карта','boleto':'Boleto',
                                 'debit_card':'Дебетовая карта','voucher':'Ваучер'})
    x['calendar'] = 'Обычный день'
    for key,label in [('holiday','Праздник'),('eve','Канун'),('promo','24.11.2017')]:
        x.loc[x[key]==1,'calendar'] = label
    x['response'] = 'Нет пары дат'
    valid = x.review_answer_timestamp.notna() & x.order_delivered_customer_date.notna()
    x.loc[valid,'response'] = 'После вручения'
    x.loc[valid & (x.review_answer_timestamp<x.order_delivered_customer_date),'response'] = 'До вручения'
    x['stars'] = x.review_score.astype('Int64').astype('string')
    x['amount'] = x.total.where(x.order_status=='delivered')
    cols = ['month','state','category','payment','timing','response','weather','calendar','segment','stars','order_status']
    labels = []
    for c in cols:
        codes,levels = pd.factorize(x[c].fillna('Нет данных'),sort=True)
        x[c] = codes
        labels.append(levels.tolist())
    body = x[cols+['amount','bad']].to_json(orient='values',double_precision=2)
    html = Path('dashboard.html.in').read_text('utf8')
    target.write_text(html.replace('__LABELS__',json.dumps(labels)).replace('__ROWS__',body),'utf8')
