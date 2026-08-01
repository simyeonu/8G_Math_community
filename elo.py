import math


def calculate_elo_change(
        user_rating,
        problem_rating,
        result
):

    """
    Elo 변화량 계산

    user_rating:
        현재 사용자 레이팅

    problem_rating:
        문제 난이도

    result:
        CORRECT / WRONG
    """



    expected = 1 / (
        1 +
        10 ** (
            (problem_rating - user_rating)
            /
            400
        )
    )



    K = 40



    if result == "CORRECT":

        change = K * (1 - expected)


    elif result == "WRONG":

        change = K * (0 - expected)


    else:

        change = 0



    return round(change)