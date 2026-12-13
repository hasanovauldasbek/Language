const foundationAlternatives = new Map([
    ['Where does Sam work?', ['an office', 'sam works in an office', 'he works in an office']],
    ['When does he meet his friend?', ['nine', '9', '9:00', 'at 9', 'at 9:00', "at nine o'clock",
        'he meets his friend at nine', 'he meets his friend at 9']],
    ['Where does Lena study?', ['home', 'lena studies at home', 'she studies at home', 'she studies english at home']],
]);

function foundationAnswerIsCorrect(question, answer) {
    const value = String(answer ?? '').trim();
    if (!value) return false;

    const [prompt, expected] = question;
    const testsExactForm = /^[.?!;:,]$/.test(expected) || /\(i\/I\)/.test(prompt);
    if (testsExactForm) return value === expected;
    const normalized = norm(value.replace(/[’‘]/g, "'"));
    return normalized === norm(expected) || foundationAlternatives.get(prompt)?.includes(normalized) === true;
}
