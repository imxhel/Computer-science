## IB Computer Science SL Internal Assessment

Some of the logic has already been implemented, particularily:

- the database schema -> [`src/database.py`](src/database.py)
- the quiz generator logic -> [`src/generator.py`](src/generator.py)
- the quiz export logic -> [`src/exporter.py`](src/exporter.py)
- question data model (id, topic, question type, etc.) -> [`src/question/model.py`](src/question/model.py)
- question service (add, update, delete, get etc.) -> [`src/question/service.py`](src/question/service.py)
- quiz data model -> [`src/quiz/model.py`](src/quiz/model.py)
- quiz service -> [`src/quiz/service.py`](src/quiz/service.py)
- result data model -> [`src/result/model.py`](src/result/model.py)
- result service -> [`src/result/service.py`](src/result/service.py)
- student data model -> [`src/student/model.py`](src/student/model.py)
- student service -> [`src/student/service.py`](src/student/service.py)

The GUI has not been implemented. Run the solution with:

```
py main.py
```

For now it should print:

```
Questions: 0
Students:  0
Quizzes:   0
```