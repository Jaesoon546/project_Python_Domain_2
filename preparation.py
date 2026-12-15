"""원자료 버전 고정, 데이터 검증 및 CSV 왕복 검사."""
import hashlib
import re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import URLError
import pandas as pd
import numpy as np

URL = 'https://raw.githubusercontent.com/wch/r-source/trunk/src/library/datasets/data/UKLungDeaths.R'
NAMES = dict(total='ldeaths', male='mdeaths', female='fdeaths')
DATES = pd.date_range('1974-01', '1979-12', freq='MS', name='date')
SNAPSHOT = '''"ldeaths" <-
stats::ts(c(3035, 2552, 2704, 2554, 2014, 1655, 1721, 1524, 1596,
2074, 2199, 2512, 2933, 2889, 2938, 2497, 1870, 1726, 1607, 1545,
1396, 1787, 2076, 2837, 2787, 3891, 3179, 2011, 1636, 1580, 1489,
1300, 1356, 1653, 2013, 2823, 3102, 2294, 2385, 2444, 1748, 1554,
1498, 1361, 1346, 1564, 1640, 2293, 2815, 3137, 2679, 1969, 1870,
1633, 1529, 1366, 1357, 1570, 1535, 2491, 3084, 2605, 2573, 2143,
1693, 1504, 1461, 1354, 1333, 1492, 1781, 1915),
1974, 1979.91666666667, 12)
"fdeaths" <-
stats::ts(c(901, 689, 827, 677, 522, 406, 441, 393, 387, 582,
578, 666, 830, 752, 785, 664, 467, 438, 421, 412, 343, 440, 531,
771, 767, 1141, 896, 532, 447, 420, 376, 330, 357, 445, 546,
764, 862, 660, 663, 643, 502, 392, 411, 348, 387, 385, 411, 638,
796, 853, 737, 546, 530, 446, 431, 362, 387, 430, 425, 679, 821,
785, 727, 612, 478, 429, 405, 379, 393, 411, 487, 574),
1974,1979.91666666667, 12)
"mdeaths" <-
stats::ts(c(2134, 1863, 1877, 1877, 1492, 1249, 1280, 1131, 1209,
1492, 1621, 1846, 2103, 2137, 2153, 1833, 1403, 1288, 1186, 1133,
1053, 1347, 1545, 2066, 2020, 2750, 2283, 1479, 1189, 1160, 1113,
970, 999, 1208, 1467, 2059, 2240, 1634, 1722, 1801, 1246, 1162,
1087, 1013, 959, 1179, 1229, 1655, 2019, 2284, 1942, 1423, 1340,
1187, 1098, 1004, 970, 1140, 1110, 1812, 2263, 1820, 1846, 1531,
1215, 1075, 1056, 975, 940, 1081, 1294, 1341),
1974, 1979.91666666667, 12)

'''
DIGEST = '541b790da702048f50ec6c63b2bb2463d8067bed9ba74d52cc11dc378ea20030'


def get_source(online=False):
    source, origin = SNAPSHOT, '내장 원문'
    if online:
        try:
            with urlopen(URL, timeout=15) as response:
                source = response.read(10000).decode('utf-8')
            origin = 'GitHub'
        except (URLError, TimeoutError, OSError):
            origin = '연결 실패로 내장 원문 사용'
    if hashlib.sha256(source.strip().encode()).hexdigest() != DIGEST:
        raise ValueError('원문 변경 감지. 출처와 기간을 대조하세요.')
    return source, origin


def validate(frame):
    if list(frame.columns) != list(NAMES) or not frame.index.equals(DATES):
        raise ValueError('열 순서 또는 월별 인덱스 오류. 1974-01부터 72개월을 확인하세요.')
    if not all(pd.api.types.is_numeric_dtype(t) for t in frame.dtypes):
        raise ValueError('숫자형 열 필요')
    bad = (~np.isfinite(frame) | (frame < 0) | (frame % 1 != 0)).any(axis=1)
    bad |= frame.total != frame.male + frame.female
    if bad.any():
        raise ValueError(f'결측·범위·정합성 오류 {frame.index[bad].strftime("%Y-%m").tolist()}')
    return frame.astype('int64')


def parse_data(source):
    # R 문장을 실행하지 않고 지정된 벡터와 시계열 메타데이터만 읽는다.
    columns = {}
    for col, name in NAMES.items():
        pattern = (rf'"{name}"\s*<-\s*stats::ts\(c\((.*?)\),'
                   r'\s*1974,\s*1979\.91666666667,\s*12\)')
        match = re.findall(pattern, source, re.S)
        if len(match) != 1 or len(match[0].split(',')) != len(DATES):
            raise ValueError(f'{name} 형식·길이 오류')
        values = pd.Series(match[0].split(',')).str.strip()
        columns[col] = pd.to_numeric(values, errors='coerce').to_numpy()
    return validate(pd.DataFrame(columns, index=DATES))


def prepare(folder, online=False):
    folder = Path(folder)
    folder.mkdir(exist_ok=True, parents=True)
    source, origin = get_source(online)
    raw = parse_data(source)
    path = folder / 'uk_lung_deaths.csv'
    raw.to_csv(path, encoding='utf-8-sig')
    data = validate(pd.read_csv(path, index_col='date', parse_dates=['date'])).asfreq('MS')
    pd.testing.assert_frame_equal(raw, data)
    (folder / 'UKLungDeaths.R').write_text(source, encoding='utf8')
    print(origin, '· 72개월 · 결측 및 합계 오류 0건 · CSV 일치')
    return data
