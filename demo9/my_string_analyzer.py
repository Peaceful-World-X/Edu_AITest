# -*- coding: utf-8 -*-
# my_string_analyzer.py

def string_analyzer(input_str, operation):
    """
    多功能字符串处理函数。

    参数:
        input_str (str): 输入字符串
        operation (int): 操作码
            1 - 反转字符串
            2 - 统计元音字母数量
            3 - 转换为大写
            4 - 计算非空格字符数
            5 - 回文检测（忽略大小写和空格）

    返回值:
        tuple: (result_value, output_str)
            result_value:
                - 操作1和3：返回处理后字符串的长度
                - 操作2和4：返回对应统计值
                - 操作5：返回1（是回文）或0（不是回文）
            output_str:
                - 处理后的字符串结果
        错误时返回 (-1, "") 或 (-2, "")
    """

    # 输入验证
    if input_str is None:
        return (-1, "")

    output_str = ""

    if operation == 1:  # 反转字符串
        output_str = input_str[::-1]
        return (len(output_str), output_str)

    elif operation == 2:  # 统计元音字母
        vowels = "aeiouAEIOU"
        count = sum(1 for c in input_str if c in vowels)
        output_str = str(count)
        return (count, output_str)

    elif operation == 3:  # 转换为大写
        output_str = input_str.upper()
        return (len(output_str), output_str)

    elif operation == 4:  # 非空格字符数
        count = sum(1 for c in input_str if c != ' ')
        output_str = str(count)
        return (count, output_str)

    elif operation == 5:  # 回文检测（忽略大小写和空格）
        cleaned = ''.join(input_str.lower().split())
        is_palindrome = cleaned == cleaned[::-1]
        output_str = "true" if is_palindrome else "false"
        return (1 if is_palindrome else 0, output_str)

    else:
        return (-2, "")  # 无效操作码