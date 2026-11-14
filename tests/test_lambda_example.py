from functools import reduce


def test_lambda_example() -> None:
    """
    Learning example: a lambda with two arguments, called directly
    """

    # If you want to store a lambda in a variable DON'T, define a function with def instead
    add_1 = lambda x, y: x + y  # noqa: E731

    print("Lambda result " + str(add_1(1, 2)))
    assert add_1(1, 2) == 3

    print("Lambda result " + str((lambda x, y: x + y)(3, 4)))


def test_lambda_example_with_map() -> None:
    """
    Learning example: map() with a named function and with a lambda
    """

    my_numbers: list[int] = [1, 2, 3, 4, 5]

    def square(x: int) -> int:
        return x ** 2

    # map(function, list) calls the function on each item, one by one:
    #   square(1) -> 1, square(2) -> 4, square(3) -> 9, and so on
    # map() gives a lazy result, so list() turns it into a real list
    squares: list[int] = list(map(square, my_numbers))
    print("Squares using named function: " + str(squares))

    # Same map() call, but the function is a lambda written inline instead of def
    # The lambda gets each item as x and returns x ** 2 (x to the power of 2)
    lambda_squares: list[int] = list(map(lambda x: x ** 2, my_numbers))
    print("Squares using lambda function: " + str(lambda_squares))

    assert squares == [1, 4, 9, 16, 25]
    assert lambda_squares == [1, 4, 9, 16, 25]


def test_lambda_example_with_filter() -> None:
    """
    Learning example: filter() with a named function and with a lambda
    """

    my_numbers: list[int] = [1, 2, 3, 4, 5]

    def is_even(x: int) -> bool:
        return x % 2 == 0

    # filter(function, list) calls the function on each item, one by one:
    #   is_even(1) -> False, is_even(2) -> True, is_even(3) -> False, and so on
    # filter() gives a lazy result, so list() turns it into a real list
    even_numbers: list[int] = list(filter(is_even, my_numbers))
    print("Even numbers using named function: " + str(even_numbers))

    # Same filter() call, but the function is a lambda written inline instead of def
    # The lambda gets each item as x and returns True if x is even (x % 2 == 0)
    lambda_even_numbers: list[int] = list(filter(lambda x: x % 2 == 0, my_numbers))
    print("Even numbers using lambda function: " + str(lambda_even_numbers))

    assert even_numbers == [2, 4]
    assert lambda_even_numbers == [2, 4]


def test_lambda_example_with_sorted_key() -> None:
    """
    Learning example: sorted() with a lambda as the key
    """

    values: list[tuple[int, str, str]] = [(1, "b", "hello"), (2, "a", "world"), (3, "c", "ok")]

    # sorted() decides the order by comparing the key value of each item
    # The lambda gets one tuple as x and returns x[1], its second item (the letter)
    # So the tuples are sorted by letter: "a", then "b", then "c"
    sorted_values: list[tuple[int, str, str]] = sorted(values, key=lambda x: x[1])
    print("Sorted by second item: " + str(sorted_values))

    # Same result with x[0] instead would sort by the number, which is already in order
    assert sorted_values == [(2, "a", "world"), (1, "b", "hello"), (3, "c", "ok")]


def test_lambda_example_with_reduce() -> None:
    """
    Learning example: reduce() with a lambda to sum a list and to find the maximum
    """

    numbers: list[int] = [1, 2, 3, 4, 5]

    # reduce(function, list) keeps one running result (acc) and combines it with each item:
    #   acc starts as 1 (the first item), then 1 + 2 = 3, 3 + 3 = 6, 6 + 4 = 10, 10 + 5 = 15
    sum_of_numbers: int = reduce(lambda acc, x: acc + x, numbers)
    print("Sum using reduce: " + str(sum_of_numbers))

    # Same idea, but the lambda keeps the bigger of acc and x, so the result is the maximum
    # "acc if acc > x else x" means: keep acc when it is bigger, otherwise take x
    # reduce() starts with acc = 1 (the first item) and then walks through the rest:
    #   acc = 1, x = 2: is 1 > 2? No, so the else part gives x -> acc becomes 2
    #   acc = 2, x = 3: is 2 > 3? No, so acc becomes 3
    #   acc = 3, x = 4: is 3 > 4? No, so acc becomes 4
    #   acc = 4, x = 5: is 4 > 5? No, so acc becomes 5
    # Nothing is left in the list, so the last acc (5) is the result
    max_value: int = reduce(lambda acc, x: acc if acc > x else x, numbers)
    print("Max using reduce: " + str(max_value))

    assert sum_of_numbers == 15
    assert max_value == 5
