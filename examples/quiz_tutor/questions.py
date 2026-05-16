"""
Quiz questions for the Python basics tutor demo.

These are deliberately simple — the point isn't the quiz content,
it's demonstrating how the persona adapts as the user struggles or succeeds.
"""

QUESTIONS = [
    {
        "id": 1,
        "topic": "Variables",
        "question": "What will `x = 5; x += 3; print(x)` output?",
        "options": ["a) 5", "b) 3", "c) 8", "d) 53"],
        "answer": "c",
        "difficulty": "easy",
    },
    {
        "id": 2,
        "topic": "Lists",
        "question": "What does `len([1, [2, 3], 4])` return?",
        "options": ["a) 3", "b) 4", "c) 5", "d) Error"],
        "answer": "a",
        "difficulty": "easy",
    },
    {
        "id": 3,
        "topic": "Strings",
        "question": "What does `'hello'[1:3]` return?",
        "options": ["a) 'hel'", "b) 'el'", "c) 'ell'", "d) 'he'"],
        "answer": "b",
        "difficulty": "medium",
    },
    {
        "id": 4,
        "topic": "Functions",
        "question": "What does this return?\n\n  def f(x, y=[]):\n      y.append(x)\n      return y\n\n  f(1); result = f(2)\n",
        "options": ["a) [2]", "b) [1, 2]", "c) [1]", "d) Error"],
        "answer": "b",
        "difficulty": "hard",
    },
    {
        "id": 5,
        "topic": "Loops",
        "question": "How many times does this loop execute?\n\n  for i in range(2, 10, 3):\n      print(i)\n",
        "options": ["a) 2", "b) 3", "c) 4", "d) 8"],
        "answer": "b",
        "difficulty": "medium",
    },
    {
        "id": 6,
        "topic": "Dictionaries",
        "question": "What happens with `d = {}; d['a'] = d.get('a', 0) + 1`? What is `d['a']`?",
        "options": ["a) 0", "b) 1", "c) None", "d) KeyError"],
        "answer": "b",
        "difficulty": "medium",
    },
    {
        "id": 7,
        "topic": "List Comprehension",
        "question": "What does `[x*2 for x in range(4) if x % 2 == 0]` produce?",
        "options": ["a) [0, 4]", "b) [0, 2, 4, 6]", "c) [2, 6]", "d) [0, 2, 4]"],
        "answer": "a",
        "difficulty": "medium",
    },
    {
        "id": 8,
        "topic": "Recursion",
        "question": "What does this return?\n\n  def mystery(n):\n      if n <= 1: return n\n      return mystery(n-1) + mystery(n-2)\n\n  mystery(5)\n",
        "options": ["a) 5", "b) 8", "c) 10", "d) 3"],
        "answer": "a",
        "difficulty": "hard",
    },
]
