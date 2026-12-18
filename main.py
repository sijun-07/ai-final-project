# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py

주의
    이 코드는 어딘가 고장나 있습니다. 어디가 왜 고장났는지 찾는 것이
    13주차의 첫 번째 일입니다. 고치기 전에 「명세」부터 복원하세요.
"""
import csv
import sys

import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)

    if not 행들:
        raise ValueError("데이터가 없는 CSV 파일입니다: %s" % 경로)

    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    수입 = {}
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = int(원값)
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0:
            if 분류 not in 수입:
                수입[분류] = 0
            수입[분류] += -값
            continue

        if 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 수입, 버림

def 묶기(남김):
    """분류별로 합계, 건수, 최댓값을 한 번에 구한다."""
    결과 = {}

    for 날짜, 분류, 값 in 남김:
        if 분류 not in 결과:
            결과[분류] = [0, 0, 값]

        결과[분류][0] += 값
        결과[분류][1] += 1

        if 값 > 결과[분류][2]:
            결과[분류][2] = 값

    return 결과

def 표_찍기(제목, 표, 단위=""):
    """분류별 숫자 하나를 큰값부터 줄 세워 찍는다."""
    print()
    print("[%s]" % 제목)

    for 분류 in sorted(표, key=lambda k: -표[k]):
        print("  %-12s %10s %s" % (분류, format(표[분류], ","), 단위))

def 분석하고_출력하기(남김, 설정):
    묶음 = 묶기(남김)

    표_찍기("분류별합계", {k: v[0] for k, v in 묶음.items()}, 설정["단위"])
    표_찍기("분류별건수", {k: v[1] for k, v in 묶음.items()}, "건")
    표_찍기("분류별최댓값", {k: v[2] for k, v in 묶음.items()}, 설정["단위"])

    return 묶음


def 결과를_CSV로_저장하기(경로, 남김, 수입, 버림, 설정):
    """분류별 합계, 건수, 최댓값과 수입 정보를 CSV로 저장한다."""
    묶음 = 묶기(남김)
    분류들 = sorted(set(묶음) | set(수입))

    with open(경로, "w", encoding="utf-8-sig", newline="") as f:
        필드명 = ["분류", "합계", "건수", "최댓값", "수입", "단위"]
        writer = csv.DictWriter(f, fieldnames=필드명)
        writer.writeheader()

        for 분류 in 분류들:
            값 = 묶음.get(분류)
            writer.writerow({
                "분류": 분류,
                "합계": 값[0] if 값 else 0,
                "건수": 값[1] if 값 else 0,
                "최댓값": 값[2] if 값 else 0,
                "수입": 수입.get(분류, 0),
                "단위": 설정["단위"],
            })

        writer.writerow({
            "분류": "버린 행 수",
            "합계": sum(버림.values()),
            "건수": "",
            "최댓값": "",
            "수입": "",
            "단위": "건",
        })

    print("결과를 저장했습니다: %s" % 경로)


def main():
    설정 = config.설정()
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 수입, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    분석하고_출력하기(남김, 설정)

    출력_경로 = sys.argv[1] if len(sys.argv) > 1 else "결과.csv"
    결과를_CSV로_저장하기(출력_경로, 남김, 수입, 버림, 설정)


if __name__ == "__main__":
    main()
