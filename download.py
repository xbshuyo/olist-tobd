"""Загрузка открытых данных. python download.py --refresh обновляет снимок."""
import json
import sys
import time
import zipfile
from pathlib import Path
import xml.etree.ElementTree as ET
import requests

RAW = Path('data')
POINTS = dict(SP=(-23.55,-46.63), RJ=(-22.91,-43.17), MG=(-19.92,-43.94),
              RS=(-30.03,-51.23), PR=(-25.43,-49.27), SC=(-27.60,-48.55),
              BA=(-12.97,-38.50), DF=(-15.79,-47.88), GO=(-16.68,-49.25), ES=(-20.32,-40.34))
URLS = {'olist.zip':'https://www.kaggle.com/api/v1/datasets/download/olistbr/brazilian-ecommerce',
        'rates.xml':'https://data-api.ecb.europa.eu/service/data/EXR/D.BRL+USD+CNY.EUR.SP00.A?startPeriod=2016-12-01&endPeriod=2018-08-31&format=genericdata'}
for year in [2017,2018]:
    URLS[f'{year}.json'] = f'https://date.nager.at/api/v3/PublicHolidays/{year}/BR'
for state,(lat,lon) in POINTS.items():
    URLS[f'{state}.json'] = (f'https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}'
        '&start_date=2017-01-01&end_date=2018-08-31&daily=weather_code,temperature_2m_mean,temperature_2m_max,precipitation_sum,wind_speed_10m_max&timezone=America/Sao_Paulo&models=era5')

def download(refresh=False):
    RAW.mkdir(exist_ok=True)
    for name,url in URLS.items():
        path = RAW/name
        if path.exists() and not refresh:
            continue
        for attempt in range(3):
            try:
                begin = time.perf_counter()
                r = requests.get(url, timeout=100)
                r.raise_for_status()
                tmp = path.with_suffix('.part')
                tmp.write_bytes(r.content)
                if name.endswith('.zip'):
                    with zipfile.ZipFile(tmp) as z:
                        assert 'olist_orders_dataset.csv' in z.namelist()
                elif name.endswith('.xml'):
                    assert ET.fromstring(r.content).find('.//{*}Obs') is not None
                else:
                    obj = json.loads(r.content)
                    assert isinstance(obj,list) or len(obj['daily']['time']) == 608
                tmp.replace(path)
                print(name,len(r.content),round(time.perf_counter()-begin,3),flush=True)
                break
            except Exception as error:
                print(name,error,flush=True)
                if attempt==2:
                    raise
                time.sleep(3*(attempt+1))

if __name__ == '__main__':
    download('--refresh' in sys.argv)
