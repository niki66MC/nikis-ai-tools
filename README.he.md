<div dir="rtl">

# Niki's AI tools

[English](README.md)

שני דברים שאני משתמש בהם עם Claude Code ו־Codex, כדי שתוכלו לבנות עם הסוכן שלכם גרסה משלכם.

- **[סקילס](#להתקין-את-הסקילס)**: אחת עשרה שגרות עבודה לבניית תוכנה עם סוכן, מהתכנון ועד pull request שעבר ביקורת. מתקינים פעם אחת.
- תיקיית **[video](video/README.md)**: איך עושים סרטונים קצרים וטובים יחד עם סוכנים. ערכה קטנה וחינמית שרצה על המחשב שלכם, העקרונות שלנו, אילו כלים שווים את זה ואיך מפתחים סגנון משלכם. הכול שם באנגלית, כי מי שקורא את זה הוא הסוכן.

![ארבעה רגעים מסרטון הדוגמה: גלגל נוגע בבלם, מוצאים חישור רפוי, מפתח מהדק אותו והגלגל מסתובב ישר](video/example/wobble.jpg)

## לעשות סרטונים

פתחו Claude Code או Codex בתיקייה ריקה וכתבו לו:

> תעשה clone ל־https://github.com/niki66MC/nikis-ai-tools, תעתיק לכאן את תיקיית video, תקרא את README.md שבתוכה, תתקין את הערכה ותראה לי את סרטון הדוגמה. אחר כך תעזור לי למצוא סגנון משלי.

צריך [Git](https://git-scm.com/downloads) ו־[Node.js](https://nodejs.org/) בגרסה 20 ומעלה.

בעותק שלכם של תיקיית הווידאו שום עדכון לא נוגע.

## להתקין את הסקילס

סקיל הוא תיקייה עם קובץ טקסט, `SKILL.md`, שאומר לסוכן איך לעשות סוג אחד של עבודה: על מה להסתכל קודם, מה לבדוק ומה להחזיר. רובו שיקול דעת שנכתב, וסקריפטים קטנים בודקים את מה שסקריפט יכול לבדוק.

צריך [Claude Code](https://code.claude.com/docs/en/setup) או [Codex](https://learn.chatgpt.com/docs/codex/cli), מספיק אחד מהם, וגם Git ו־[Python](https://www.python.org/downloads/) בגרסה 3.10 ומעלה. בטרמינל, עבור Claude Code:

<div dir="ltr">

```
claude plugin marketplace add niki66MC/nikis-ai-tools
claude plugin install friends@nikis-ai-tools
```

</div>

עבור Codex:

<div dir="ltr">

```
codex plugin marketplace add niki66MC/nikis-ai-tools
codex plugin add friends@nikis-ai-tools
```

</div>

אחר כך פותחים שיחה חדשה ומבקשים מה שרוצים, במילים שלכם. הסוכן בוחר סקיל כשהבקשה מתאימה לו. כדי לקרוא לסקיל בשם, מקלידים <code dir="ltr">/friends:how</code> ב־Claude Code או <code dir="ltr">$friends:how</code> ב־Codex.

**כדאי להתחיל עם `how`.** הוא לא משנה כלום. בפרויקט שאתם מכירים, שאלו: *איך ההתחברות עובדת פה?*

## למה כל אחד טוב

**לבנות**
- לפני שבונים משהו שהוא יותר מכמה שורות: **[architect](skills/architect/SKILL.md)** מוצא את העיצוב הפשוט ביותר שעושה את העבודה ומחלק אותו למשימות.
- לבצע את התוכנית: **[implement](skills/implement/SKILL.md)** כותב קודם בדיקה ואז קוד, ועושה commit לכל משימה. אפשר לעצור מתי שרוצים, והשיחה הבאה ממשיכה מהקובץ שהוא שומר.
- כשהקוד מוכן: **[ship](skills/ship/SKILL.md)** פותח pull request עם הוכחה שזה עובד וביקורת של סוכן שלא כתב את הקוד. הוא עוצר לפני המיזוג, אלא אם ביקשתם למזג.

**לתקן ולבדוק**
- כשמשהו נשבר: **[fix-bug](skills/fix-bug/SKILL.md)** גורם לבאג לקרות, מוצא איפה הוא באמת מתחיל, מתקן שם ומראה את אותה בדיקה עוברת.
- כדי לדעת שהאפליקציה עובדת: **[verify-app](skills/verify-app/SKILL.md)** מריץ אותה ובודק כל פיצ'ר כמו משתמש, או מחפש באגים שאף אחד לא דיווח עליהם.
- לקבל דעה שנייה וכנה: **[critique](skills/critique/SKILL.md)** נותן לסוכן שלא עשה את העבודה לבקר אותה, ומתקן רק מה שבאמת לא בסדר. אם יש לכם גם Claude Code וגם Codex, כל אחד יכול לבקר את השני.

**להבין**
- להבין קוד לפני שמשנים אותו: **[how](skills/how/SKILL.md)** מסביר איך חלק ממנו עובד ולמה, עם השורות המדויקות.
- לענות על שאלה ברצינות: **[research](skills/research/SKILL.md)** מביא מקור וציטוט מאחורי כל ממצא, מסמן מה רק השערה, ואומר מה הוא לא הצליח לברר.

**ליצור**
- לעצב עמוד או מסך, או לבקר עיצוב קיים: **[design](skills/design/SKILL.md)** דואג שזה לא ייראה כמו משהו שנוצר אוטומטית.
- לכתוב הוראות לסוכן אחר: **[write-prompt](skills/write-prompt/SKILL.md)** מנסח אותן כך שיגידו מה שהתכוונתם וישאירו לו מקום לחשוב.
- לא להסביר את הפרויקט כל פעם מחדש: **[project-memory](skills/project-memory/SKILL.md)** שומר בתוך הריפו מה הפרויקט, מה הוחלט ומה הלאה.

**למה לצפות.** מודל חזק עושה הרבה מזה טוב גם בלי סקילס, והבדיקות שלי עד עכשיו לא מצאו קפיצה ברורה באיכות. מה שמקבלים הוא שגרה יציבה: אותה תשומת לב בכל פעם, ועבודה שעוצרת ומראה לכם הוכחה.

**מה הם עושים במחשב שלכם.** הם עובדים בתוך הפרויקט, וכמה מהם מפעילים סוכנים נוספים, מה שמנצל יותר מהמכסה שלכם. הסקילס `architect`, `implement`, `fix-bug` ו־`verify-app` עושים commit על branch. הסקיל `fix-bug` עשוי להזיז הצידה לרגע שינויים שעוד לא עשיתם להם commit; הוא אומר לכם ומחזיר אותם. הסקיל `project-memory` מוסיף לריפו הוראות ששיחות הבאות פועלות לפיהן, למשל לעשות commit כשעוצרים, ו־push אם אתם מרשים. הסקיל `ship` עושה push ל־branch ופותח pull request. הסקיל `critique` שומר את ההערות בתיקייה הזמנית, ויכול לשלוח את העבודה גם לכלי השני אם יש לכם את שניהם. הסקיל `design` זוכר אילו עיצובים בחרתם, בקובץ <code dir="ltr">~/.claude/design-taste.md</code>.

חלקם צריכים עוד משהו: `ship` משתמש ב־[GitHub CLI](https://cli.github.com/) כדי לפתוח pull request (מתחברים פעם אחת עם <code dir="ltr">gh auth login</code>). הסקיל `design`, וגם `verify-app` באפליקציות ווב, משתמשים ב־[Node.js](https://nodejs.org/) וב־[Playwright](https://playwright.dev/) בתוך הפרויקט (<code dir="ltr">npm i -D playwright</code> ואז <code dir="ltr">npx playwright install chromium</code>).

## עדכונים

עדכון אוטומטי מביא למחשב שלכם הוראות וסקריפטים ששיניתי, והסוכן פועל לפיהם לפני שקראתם אותם. אז כדאי להחליט:

- אצל **Claude Code** מתעדכנים רק כשמריצים את שתי הפקודות האלה. לעדכון אוטומטי: <code dir="ltr">/plugin</code>, אחר כך **Marketplaces**, `nikis-ai-tools` ו־**Turn on auto-update**.

  <div dir="ltr">

  ```
  claude plugin marketplace update nikis-ai-tools
  claude plugin update friends@nikis-ai-tools
  ```

  </div>

- אצל **Codex** הגרסה החדשה מגיעה בכל הפעלה. כדי להישאר בגרסה שקראתם, מוסיפים <code dir="ltr">--ref &lt;commit&gt;</code> לשורת ה־<code dir="ltr">marketplace add</code> (אם זה כבר מותקן, קודם מסירים), עם commit [מהרשימה הזאת](https://github.com/niki66MC/nikis-ai-tools/commits).

## לקרוא ולשנות

קראו סקיל לפני שאתם סומכים עליו; כל אחד הוא עמוד או שניים באנגלית פשוטה. הם כתובים לפי הדרך שבה אני עובד, והגרסה הכי טובה בשבילכם היא זו ששיניתם. מעתיקים את התיקייה של הסקיל אל <code dir="ltr">~/.claude/skills/</code> (ב־Claude Code) או אל <code dir="ltr">~/.agents/skills/</code> (ב־Codex) ועורכים את העותק, או מבקשים מהסוכן. קוראים לו בשם הקצר, בלי <code dir="ltr">friends:</code>, ועדכונים לא נוגעים בו. המקור נשאר מותקן לידו, אז כדי להיות בטוחים שרץ שלכם קוראים לו בשם: <code dir="ltr">/how</code> ב־Claude Code, או <code dir="ltr">$how</code> ב־Codex.

## הסרה

<div dir="ltr">

```
claude plugin marketplace remove nikis-ai-tools
```

```
codex plugin remove friends@nikis-ai-tools
codex plugin marketplace remove nikis-ai-tools
```

</div>

## רישיון

מה שאני כתבתי נמצא תחת [MIT](LICENSE): מותר להשתמש, לשנות ולהעביר הלאה, ולצרף את נוסח הרישיון. מה שאחרים יצרו נשאר תחת הרישיון שלו: ארבעת הצלילים ב־`video/example/sounds` הם של Kenney ונשארים [CC0](video/example/sounds/LICENCE-kenney.txt), והכלים של הערכה רשומים [כאן](video/TOOLS.md#in-the-kit).

</div>
