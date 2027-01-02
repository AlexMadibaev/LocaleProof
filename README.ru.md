# LocaleProof by MGS

Инструмент для дизайнеров и веб-разработчиков. Проверяет реальные файлы шрифтов на поддержку символов, сравнивает переводы JSON, опционально проверяет переполнение и обрезку текста через Chromium.

## Быстрый старт

[Первый тест за минуту (EN)](docs/first-check.md) · [Готовый шаблон GitHub Actions](examples/github-actions/localeproof.yml).

Для дизайнеров: откройте [сравнение шрифтов](https://localeproof-mgs-preview.alexandr-madibaev.chatgpt.site/?demo=tajik), снимите выбор алфавита, если нужны только символы вашей надписи, вставьте текст и снова нажмите Compare fonts. Проверьте затем реальный рендер в редакторе. Для разработчиков: [ошибка в переменной](https://localeproof-mgs-preview.alexandr-madibaev.chatgpt.site/?demo=translations) и [исправленный перевод](https://localeproof-mgs-preview.alexandr-madibaev.chatgpt.site/?demo=translations-fixed).

[Версия в браузере](https://localeproof-mgs-preview.alexandr-madibaev.chatgpt.site/) работает без установки. Для командной строки и локальной панели установите Python 3.10+ и пакет напрямую, Git не требуется; для зависимостей нужен интернет.

```powershell
python -m pip install https://github.com/AlexMadibaev/LocaleProof/releases/download/v0.3.0/localeproof-0.3.0-py3-none-any.whl
localeproof --version
localeproof serve
```

Откройте http://127.0.0.1:8765. Оба пакета собраны CI из релизного коммита v0.3.0; wheel проверен на Linux (Python 3.13) без Git в PATH. [Скачать пакеты](https://github.com/AlexMadibaev/LocaleProof/releases/tag/v0.3.0).

## Запуск из исходников на Windows
1. Скачайте архив исходного кода со страницы релиза и распакуйте его в рабочую папку.
2. Установите Python 3.10+ (с добавлением в PATH).
3. Дважды нажмите `start-windows.bat`. При первом запуске потребуется интернет для установки зависимостей.
4. Откройте http://127.0.0.1:8765, если браузер не открылся автоматически.

Шрифты и тексты обрабатываются локально, не отправляются внешним сервисам. Публичная браузерная версия: https://localeproof-mgs-preview.alexandr-madibaev.chatgpt.site . Она обрабатывает файлы в браузере. Python-сервис остаётся локальным.

## Команды
```powershell
.venv\Scripts\activate
localeproof font "C:\Windows\Fonts\arial.ttf" --locales tg ru kk --text "Ғғ Ӣӣ Ққ Ӯӯ Ҳҳ Ҷҷ"
localeproof locale examples/locales/en.json examples/locales/tg.json --json
```

Для проверки сайтов (следующий этап тестирования):
```powershell
python -m pip install -e ".[browser]"
playwright install chromium
localeproof website https://example.com --widths 390 768 1440
```

## Узбекский алфавит 2027 (предварительная версия в исходниках)

Новый необязательный профиль `uz-2027` проверяет 57 кодовых точек, включая Ğğ, Öö, Şş и Çç. Согласно [закону O‘RQ-1184, статья 1](https://www.lex.uz/docs/8548754), новая редакция алфавита вступает в силу 22 апреля 2027 года. Исходный профиль `uz` (54 кодовые точки) сохранён; для смешанных текстов можно выбрать оба профиля или ввести точный текст. Это проверка наличия символов в шрифте, не орфографии или юридического соответствия. Релиз v0.3.0 не изменён; новый профиль доступен в исходниках ветки master.

## Что важно
- Проверка cmap: наличие буквы в файле, не гарантия качества её рисунка или корректного отображения в сложных письменностях.
- Проверка переводов: ошибки ключей, пустые строки, часто используемые переменные. Сложные ICU-шаблоны пока не полностью поддержаны.
- Формат WOFF2 требует Brotli, указанного в зависимостях.
- Приложение использует локальный сервер, не предназначенный для прямой публикации в интернет.
- MIT. Заявка на программу поддержки пока не подавалась.

## Дальнейшая разработка
1. Проверить браузерный аудит на реальных RU/TJ/EN интерфейсах и добавить отчёты со скриншотами.
2. Расширить рекомендации из проверенных файлов и добавить каталог свободных шрифтов.
3. Развивать публичный репозиторий, инструкции и тесты.
4. Собрать реальную обратную связь и фактические примеры использования; только потом подаваться в Codex for Open Source.


## GitHub Actions

Подключите проверку JSON-переводов в CI. Пример и параметры — в [английском README](README.md#ci-integration).

[Посмотреть демонстрацию](https://localeproof-mgs-preview.alexandr-madibaev.chatgpt.site/) · [Сообщить об ошибке](https://github.com/AlexMadibaev/LocaleProof/issues/new/choose).

## Реальный пример: таджикские символы

[Сравнить Unbounded и Fira Sans](https://localeproof-mgs-preview.alexandr-madibaev.chatgpt.site/?demo=tajik). Проверены исходные шрифты из Google Fonts: Fira Sans покрывает 70 из 70 букв таджикского алфавита, Unbounded — 58 из 70. Результат относится только к этим файлам. [Источники и лицензии](browser/fonts/SOURCES.md).

[Проверить ошибку переменной в переводе](https://localeproof-mgs-preview.alexandr-madibaev.chatgpt.site/?demo=translations).

Новый отдельный GitHub Action для проверки шрифтов: `AlexMadibaev/LocaleProof/actions/font@v0.3.0`. Пример настройки в английском README.

## Сравнение переводов по ID

Если экспорт содержит массив записей с полями `id` и `translation`, порядок записей может отличаться от языка к языку. [Пример и адаптер](docs/keyed-catalogs.md) преобразуют записи в словарь по ID без изменения исходников. Обычные массивы по-прежнему сравниваются по позиции.
