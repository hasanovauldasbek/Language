"""Build the active English 2.4 app using the archived release and current sources."""

from pathlib import Path
import re


WORKSPACE = Path(__file__).resolve().parent
RELEASES = WORKSPACE.parents[1] / '01_RELEASES'
APP = 'English-International-2.4-Grammar.html'


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f'Expected one occurrence of {old[:80]!r}')
    return text.replace(old, new, 1)


def main():
    source = RELEASES / 'ENGLISH-GRAMMAR-2.4'
    released = (source / APP).read_text(encoding='utf-8')
    original = (RELEASES / 'ENGLISH-FOUNDATION-2.0/foundation.js').read_text(encoding='utf-8').rstrip('\n')
    checking = (WORKSPACE / 'foundation-checking.js').read_text(encoding='utf-8')
    progress = (WORKSPACE / 'foundation-progress.js').read_text(encoding='utf-8').rstrip('\n')
    current = replace_once(original, 'function results(', '\n' + checking + '\nfunction results(')
    current = replace_once(current, 'ok=norm(a)===norm(q[1])', 'ok=foundationAnswerIsCorrect(q,a)')
    current = replace_once(current, "norm(r.answers[k+i]||'')===norm(q[1])", 'foundationAnswerIsCorrect(q,r.answers[k+i])')
    old_progress = re.search(r"let S=clean\(\).*?(?=const unit=)", current)[0]
    current = replace_once(current, old_progress,
                           progress + "\nlet S=loadFoundationProgress(), tab='Learn',idx=0;"
                           '\nif(foundationMigration)save();\n')
    current = replace_once(current, "S=x;save();idx=0;render();el('fmsg').textContent='Профиль восстановлен.'",
                           "if(await save(x)){idx=0;render();el('fstorage').textContent='Профиль восстановлен.'}")
    current = replace_once(current, 'Учебный зачёт сохранён.', 'Учебный зачёт отмечен.')
    active = replace_once(released, original, current)
    active = replace_once(active, '<details><summary>Резервная копия Foundation 2.0</summary>',
                          '<p id="fstorage" class="result" role="status"></p>'
                          '<details><summary>Резервная копия Foundation 2.0</summary>')
    previous_academy = 'LINGUA-07.3-EN/release/Lingua-Studio-7.3-English.html'
    active = replace_once(active, f'href="../{previous_academy}"', f'href="../../01_RELEASES/{previous_academy}"')
    for name in ('checkpoint-05.html', 'checkpoint-05.js'):
        before = (source / name).read_text(encoding='utf-8').rstrip('\n')
        after = (WORKSPACE / name).read_text(encoding='utf-8').rstrip('\n')
        active = replace_once(active, before, after)
    (WORKSPACE / APP).write_text(active, encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
