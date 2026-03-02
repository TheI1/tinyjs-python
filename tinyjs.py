with open("tiny.js", encoding="UTF-8") as file:
    code = file.read() + "\0"

whitespace = {" ", "\n"}
num = set("0123456789.")
scope = {"console":{"log": print, "input": input}}
scope["globalThis"] = scope
def exec_js(code: str, i=0, p=0, l=[], word_src=scope, end:str=""):
    word_src = scope if word_src is None else word_src
    b = None
    while code[i] in whitespace: i += 1
    if code[i].isalpha() or code[i] == "_":
        v = True
        while True:
            b = i
            while code[i].isalnum() or code[i] == "_": i += 1
            b = code[b:i]
            while code[i] in whitespace: i += 1
            if b == "var":
                v = False
            else:
                break
        if code[i] == "=":
            word_src[b], i = exec_js(code, i + 1, 1)
        b = word_src[b] if v else None
    elif code[i] in num:
        b = i
        while code[i] in num: i += 1
        b = float(code[b:i])
    elif code[i] == "-":
        c, i = exec_js(code, i + 1, 1)
        b = -c
    elif code[i] == "\"":
        i += 1
        b = ""
        while code[i] != "\"":
            if code[i] == "\\":
                i += 1
                b += code[i].replace("n", "\n")
            else:
                b += code[i]
            i += 1
        i += 1
    while code[i] in whitespace: i += 1
    while True: # continue doing operaters as long as we land on them
        if code[i] == ".":
            b, i = exec_js(code, i + 1, p, word_src=b)
        elif code[i] == "+" and p < 10:
            c, i = exec_js(code, i + 1, 10)
            b += c
        elif code[i] == "-" and p < 10:
            c, i = exec_js(code, i + 1, 10)
            b -= c
        elif code[i] == "*" and p < 100:
            c, i = exec_js(code, i + 1, 100)
            b *= c
        elif code[i] == "/" and p < 100:
            c, i = exec_js(code, i + 1, 100)
            b /= c
        elif code[i] == "," and p < 5:
            l.append(b)
            b, i = exec_js(code, i + 1, 5)
        elif code[i] in {";", "\n"} and p == 0:
            _, i = exec_js(code, i + 1, 1)
        elif code[i] == "(":
            i += 1
            if callable(b):
                c = []
                e, i = exec_js(code, i, 1, c, end=")")
                c.append(e)
                b = b(*c)
            i += 1
            l = []
        elif end == "" or code[i] == end:
            return b, i
        else:
            print(f"expected '{end}' got '{code[i]}'")
scope["exec"] = lambda code: exec_js(code + "\0", end="\0")[0]

exec_js(code)