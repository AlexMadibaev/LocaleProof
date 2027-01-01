# LocaleProof by MGS — версия 0.2.0

Инструмент для дизайнеров и веб-разработчиков. Проверяет реальные файлы шрифтов на поддержку символов, сравнивает переводы JSON, опционально проверяет переполнение и обрезку текста через Chromium.

## Запуск на Windows
1. Распакуйте архив в рабочую папку.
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

## Что важно
- Проверка cmap: наличие буквы в файле, не гарантия качества её рисунка или корректного отображения в сложных письменностях.
- Проверка переводов: ошибки ключей, пустые строки, часто используемые переменные. Сложные ICU-шаблоны пока не полностью поддержаны.
- Формат WOFF2 требует Brotli, указанного в зависимостях.
- Приложение использует локальный сервер, не предназначенный для прямой публикации в интернет.
- MIT. Заявка на программу поддержки пока не подавалась.

## Дальнейшая разработка
1. Проверить браузерный аудит на реальных RU/TJ/EN интерфейсах и добавить отчёты со скриншотами.
2. Расширить рекомендации из проверенных файлов и добавить каталог свободных шрифтов.
3. Пройти ревью, создать публичный репозиторий с релизом и инструкциями.
4. Собрать реальную обратную связь и фактические примеры использования; только потом подаваться в Codex for Open Source.


## GitHub Actions

Подключите проверку JSON-переводов в CI. Пример и параметры — в [английском README](README.md#ci-integration).

[Посмотреть демонстрацию](https://localeproof-mgs-preview.alexandr-madibaev.chatgpt.site/) · [Сообщить об ошибке](https://github.com/AlexMadibaev/LocaleProof/issues/new/choose).

## Реальный пример: таджикские символы

[Сравнить Unbounded и Fira Sans](https://localeproof-mgs-preview.alexandr-madibaev.chatgpt.site/?demo=tajik). Проверены исходные шрифты из Google Fonts: Fira Sans покрывает 70 из 70 букв таджикского алфавита, Unbounded — 58 из 70. Результат относится только к этим файлам. [Источники и лицензии](browser/fonts/SOURCES.md).

[Проверить ошибку переменной в переводе](https://localeproof-mgs-preview.alexandr-madibaev.chatgpt.site/?demo=translations).

Новый отдельный GitHub Action для проверки шрифтов: `AlexMadibaev/LocaleProof/actions/font@v0.3.0`. Пример настройки в английском README.
