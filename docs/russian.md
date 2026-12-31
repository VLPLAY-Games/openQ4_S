# Russian text and speech on Switch

The Switch port already includes Russian menu strings and Cyrillic fonts.
For a PC copy with Russian strings and speech stored in **English** slots,
the helper below puts those assets in the paths used by `sys_lang "russian"`.
It works locally with Python 3.8 or newer and the standard library.
Run `python3 tools/switch/prepare_russian.py TEXT.pk4 VOICES.pk4 OUTPUT_DIR`
from the repository root. Copy the resulting `zpak_russian.pk4` to
`sdmc:/switch/openQ4/q4base/`, then set `seta sys_lang "russian"` in
`baseoq4/openQ4Config.cfg` with the game closed.

If your copy already has `zpak_russian.pk4`, keep it and skip conversion.
The helper does not translate English speech or detect the spoken language.
Check that the voice pack actually contains Russian recordings.

## Подготовка русского пакета

Если в вашей копии уже есть `zpak_russian.pk4`, переходите к настройке языка.
Для сборки на ПК нужны два архива из вашей русской версии Quake 4.

- Первый содержит русский текст в `strings/english_code.lang`,
  `strings/english_guis.lang` и `strings/english_maps.lang` в Windows-1251 или UTF-8.
- Второй содержит русские реплики Ogg Vorbis в `sound/vo_english/`. Проверьте язык на слух.
  По имени файла утилита не может отличить русскую речь от английской.

Из корня репозитория запустите команду, подставив свои пути. Третий аргумент
указывает существующую папку для результата. В Windows вместо `python3` можно
использовать `py -3`.

```sh
python3 tools/switch/prepare_russian.py "RT/zpak_english.pk4" "RV/zpak_english_01.pk4" .
```

Скопируйте полученный `zpak_russian.pk4` в `sdmc:/switch/openQ4/q4base/`.
Сохраните исходные файлы и английские пакеты для отсутствующих реплик.
Утилита не заменяет существующий файл. Для повторной сборки выберите пустую папку.

## Настройка языка

Закройте игру. Сохраните копию `sdmc:/switch/openQ4/baseoq4/openQ4Config.cfg`
и измените в нём строку выбора языка на `seta sys_lang "russian"`.
Запустите игру, проверьте меню, текст задания и речь в первой миссии.
Для возврата к прежним настройкам восстановите копию конфигурации.

Если слышна английская речь, проверьте, какой архив вы передали вторым.
Игра использует английскую реплику, когда не находит русскую.

Пакет содержит три таблицы текста и озвучку. Субтитры диалогов
(`english_lips.lang`) не переносятся и могут остаться английскими.
Не прикладывайте архивы игры или собранный пакет к отчётам на GitHub.
