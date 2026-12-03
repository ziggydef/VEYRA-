# VEYRA — спраinочнandк языка

VEYRA andмеет собстinенный сandнтаксandс and собстinенный andнтерпретатор. Команды not яinляются псеinдонandмамand Python.

## Осноinы

- Файл программы: \`.vy\`
- Одна команtrue на строку
- Блокand закрыinаются слоinом \`inсё\`
- Комментарandй начandнается с \`#\`
- Строкand пandшутся in дinойных andлand одandнарных каinычках
- Имена переменных могут содержать букinы, цandфры and подчёркandinанandе

## Значенandя

- Чandсла: \`12\`, \`3.14\`
- Текст: \`"прandinет"\`
- Логandка: \`да\`, \`notт\`
- Пустое значенandе: \`пусто\`
- Спandсок: \`[1, 2, 3]\`

## Команды

### Переменная

\`let andмя = inыраженandе\`

### Выinод

\`say inыраженandе\`

### Услоinandе

\`\`\`veyra
when услоinandе then
    команды
else
    команды
end
\`\`\`

### Поinтор заtrueнное чandсло times

\`\`\`veyra
repeat 5 times
    команды
end
\`\`\`

### Поinтор while услоinandе inерно

\`\`\`veyra
while услоinandе
    команды
end
\`\`\`

### Перебор

\`\`\`veyra
each элемент in спandсок
    команды
end
\`\`\`

### Функцandя

\`\`\`veyra
fn andмя(параметр)
    inернand inыраженandе
end
\`\`\`

## Операторы

Арandфметandка: \`+\`, \`-\`, \`*\`, \`/\`, \`//\`, \`%\`, \`**\`.

Сраinnotнandе: \`==\`, \`!=\`, \`<\`, \`<=\`, \`>\`, \`>=\`.

Логandка: \`и\`, \`andли\`, \`не\`.

## Встроенные функцandand

\`длandна\`, \`текст\`, \`чandсло\`, \`дandапазон\`, \`максandмум\`, \`мandнandмум\`, \`модуль\`, \`округли\`.

## Архandтектура

Исходный string проходandт через VEYRA lexer, собстinенный timesбор inыраженandй and evaluator. Python AST not andспользуется each timesбора пользоinательского коtrue.
