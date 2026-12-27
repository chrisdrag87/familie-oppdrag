# Add your own language

**English**

The source text is Norwegian. Each other language is one file with the Norwegian sentence on the left and yours on the right. English is the easiest file to start from.

1. Copy `custom_components/familie_oppdrag/frontend/sprak/en.json` to your language code, for example `de.json`.
2. Translate the text on the right. Keep `{0}` and `{1}`: they are replaced with names and numbers, and may change places.
3. Change these at the top or bottom of the file:

| Key | What it is |
|---|---|
| `_navn` | The name of the language, as shown in the settings |
| `_dager` | The weekdays, starting with Sunday |
| `_mnd` | The months, starting with January |
| `_kort` | Short names of the weekdays, starting with Monday |
| `_land` | Words that differ in one country, such as `US`. Can be left out |

4. Copy `translations/en.json` to `translations/de.json` for the settings in Home Assistant.
5. Try it without Home Assistant: `python3 tools/demo.py --sprak=de --land=DE --valuta=EUR`. A sentence that is missing is shown in Norwegian.
6. Run `python3 -m pytest -q`, and send a pull request.

Typing events as a sentence understands the weekdays and months from your file. The words for today, tomorrow and every are English for now, except in Norwegian and Danish.
