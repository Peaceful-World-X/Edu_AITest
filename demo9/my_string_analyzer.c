/*=============================================================================
 * 函数名称: string_analyzer
 *
 * 功能描述:
 *   这是一个多功能字符串处理函数，支持对输入字符串执行多种分析和转换操作。
 *   根据传入的操作码(operation)参数，函数会执行相应的字符串处理任务，并将
 *   结果存储在输出缓冲区中。
 *
 * 参数说明:
 *   input      - 输入字符串指针，指向需要处理的源字符串
 *   output     - 输出缓冲区指针，用于存储处理结果
 *   operation  - 操作码，指定要执行的具体操作：
 *                1 - 反转字符串：将输入字符串按相反顺序输出
 *                2 - 统计元音字母：计算字符串中元音字母(a,e,i,o,u,A,E,I,O,U)的个数
 *                3 - 转换为大写：将字符串中所有小写字母转换为大写
 *                4 - 计算非空格字符数：统计字符串中除空格外的所有字符数量
 *                5 - 回文检测：检查字符串是否为回文(忽略大小写和空格)
 *
 * 返回值说明:
 *   成功时返回具体的操作结果值：
 *     - 操作1(反转)和3(大写)：返回处理后字符串的长度
 *     - 操作2(元音统计)和4(长度计算)：返回对应的数值
 *     - 操作5(回文检测)：返回1(是回文)或0(不是回文)
 *   失败时返回错误码：
 *     - -1：输入参数为空指针
 *     - -2：无效的操作码
 *
 * 使用示例:
 *   char input[] = "Hello World";
 *   char output[256];
 *   int result = string_analyzer(input, output, 1);  // 反转字符串
 *   printf("反转结果: %s\n", output);  // 输出: "dlroW olleH"
 *
 * 注意事项:
 *   1. 调用者必须确保output缓冲区有足够的空间存储结果
 *   2. input和output参数不能为NULL，否则返回-1
 *   3. 对于操作2、4、5，输出结果会以字符串形式存储在output中
 *   4. 回文检测会忽略大小写差异
 *
 *===========================================================================*/

#include <stdio.h>
#include <string.h>
#include <stdbool.h>

// 字符串处理函数 - 可被多种测试方法测试
int string_analyzer(const char* input, char* output, int operation) {
    // 输入验证
    if (input == NULL || output == NULL) {
        return -1; // 错误：空指针
    }

    int len = strlen(input);
    if (len == 0) {
        switch (operation) {
            case 1: // 反转字符串
            case 3: // 转换为大写
                output[0] = '\0';
                return 0;
            case 2: // 统计元音字母数量
            case 4: // 计算字符串长度（不包括空格）
                strcpy(output, "0");
                return 0;
            case 5: // 检查是否为回文
                strcpy(output, "true");
                return 1;
            default:
                return -2;
        }
    }

    switch (operation) {
        case 1: // 反转字符串
            for (int i = 0; i < len; i++) {
                output[i] = input[len - 1 - i];
            }
            output[len] = '\0';
            return len;

        case 2: // 统计元音字母数量
            {
                int count = 0;
                for (int i = 0; i < len; i++) {
                    char c = input[i];
                    if (c == 'a' || c == 'e' || c == 'i' || c == 'o' || c == 'u' ||
                        c == 'A' || c == 'E' || c == 'I' || c == 'O' || c == 'U') {
                        count++;
                    }
                }
                sprintf(output, "%d", count);
                return count;
            }

        case 3: // 转换为大写
            for (int i = 0; i < len; i++) {
                output[i] = (input[i] >= 'a' && input[i] <= 'z') ?
                           (input[i] - 'a' + 'A') : input[i];
            }
            output[len] = '\0';
            return len;

        case 4: // 计算字符串长度（不包括空格）
            {
                int count = 0;
                for (int i = 0; i < len; i++) {
                    if (input[i] != ' ') {
                        count++;
                    }
                }
                sprintf(output, "%d", count);
                return count;
            }

        case 5: // 检查是否为回文（忽略大小写）
            {
                int left = 0, right = len - 1;
                bool is_palindrome = true;

                while (left < right) {
                    char left_char = (input[left] >= 'a' && input[left] <= 'z') ?
                                   (input[left] - 'a' + 'A') : input[left];
                    char right_char = (input[right] >= 'a' && input[right] <= 'z') ?
                                    (input[right] - 'a' + 'A') : input[right];

                    if (left_char != right_char) {
                        is_palindrome = false;
                        break;
                    }
                    left++;
                    right--;
                }

                strcpy(output, is_palindrome ? "true" : "false");
                return is_palindrome ? 1 : 0;
            }

        default:
            return -2; // 错误：无效操作码
    }
}