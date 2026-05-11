def isfloat(number) -> bool:
    """
    Checks if number is a float.
    :param number: number to check
    :return: True if number is a float, else False
    """
    try:
        float(number)
        return True
    except ValueError:
        return False