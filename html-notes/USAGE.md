# html-notes: usage

html-notes adds a personal notes layer to a standalone HTML page, such as a tutorial, a report or a slide deck. You read the page in a browser and attach notes, highlights and strike-throughs to its text. An AI can then work through the notes you queue for it: fix the text, answer your questions, delete the words you crossed out. You check its work in the page.

## Contents

- [How it works](#how-it-works)
- [Set up a page](#set-up-a-page)
- [Features](#features)
- [Work with an AI](#work-with-an-ai)
- [Scripts](#scripts)
- [Put a page on a web server](#put-a-page-on-a-web-server)
- [Limits](#limits)
- [Suggested features to implement (TODO)](#suggested-features-to-implement-todo)

## How it works

A page with notes uses two files in the same folder:

| File | What it holds |
|---|---|
| `page.html` | The page, plus a copy of the notes code between `<!-- html-notes:…:begin -->` and `<!-- html-notes:…:end -->` markers. |
| `page.notes.js` | Your notes, highlights and strikes, as JSON inside `window.NOTES = …;`. |

The notes file is a `.js` file, not a `.json` file. A page opened from disk (`file://`) can load a script next to it, but it cannot read a data file next to it.

Saving needs Chrome or Edge. These browsers can write to a folder on your computer, after you allow it once. Every change is written to `page.notes.js` at once. Safari and Firefox show the notes, highlights and AI replies, but cannot change them.

Each note stores the text of its paragraph, the text of the two paragraphs next to it, and the headings of its section. When the page is edited or regenerated, a note finds its paragraph again by that text. The AI also gets this text as the setting of the note (see [Conversations](#conversations)). A highlight also stores its exact words and the 32 characters on each side of them.

## Set up a page

1. Run the setup script on the page:

    ```bash
    python3 ~/.claude/skills/html-notes/scripts/add_notes.py page.html
    ```

    The script adds the notes code to the page and creates an empty `page.notes.js`. It never overwrites an existing notes file.

2. Open the page in Chrome.
3. Add a note. The first time, a dialog asks whether to save your notes to the file. **Yes, choose folder**: choose the folder that contains the page (the dialog shows its full path, which one click selects for copying); Chrome remembers it for every page in that folder. **Later**: the notes stay in this browser, and the dialog asks again the next time you open the page. **No**: the notes stay in this browser, and the dialog does not ask again for this page; the red warning in the toolbar still lets you connect.

To set up and test a page in one step, run `check_notes.py` on it instead (see [Scripts](#scripts)).

Run `add_notes.py` again in these cases:

- **The skill was improved.** Each page holds its own copy of the notes code, so a page gets new features only when the script runs on it again. To update all your pages at once, run `add_notes.py --all FOLDER`. To see which pages are out of date without changing them, add `--check`. It updates only pages that already have notes, skips `bak` and `backup` folders, and keeps each page's notes file and banner.
- **The HTML was regenerated** and the notes code is gone. The notes file is not affected, so your notes come back.

To take the notes code out of a page, run `add_notes.py --remove page.html`. The notes file stays.

A notes file belongs to one page, and only `add_notes.py` links them. Do not write the notes script tag or copy the notes code into a page by hand, and do not build a page by copying one that has notes. A page whose notes code was made for another page shows a red warning and stays read-only, so it cannot write over the other page's notes. Run `add_notes.py` on it: the script gives it its own notes file and removes any other link.

## Features

### Notes

Move the pointer over a paragraph, equation, figure or list item. Click the gold **+** at its left. Type the note and press Ctrl+Enter or Cmd+Enter to save it, or Esc to cancel. Ctrl+Shift+Enter or Cmd+Shift+Enter, or the **Save for AI** button, saves the note and queues it for the AI. The save keys also work after a mouse click has moved the focus out of the note. If the page still covers or clips the note, the text box floats above the page until you save or cancel. `$…$` math in a note is rendered if the page uses KaTeX or MathJax.

While you are in a note, every key acts on that note only. No shortcut of the page or of the toolbar works: for example, the "o" and arrow keys of a slide deck do not change slides. This holds while the note's text box is open, even after a mouse click elsewhere, and while the keyboard focus is on one of the note's buttons. The mouse still works, and so do browser shortcuts such as Cmd+C. The shortcuts come back when you save or cancel the note.

### Conversations

A note is a conversation. Below the AI's answer, click **Reply to AI** and write your next question or correction. **Reply to AI** appears only when the AI's message is the last one; until the AI answers, use ✎ to change what you wrote. Sending the reply queues the note for the AI. On its next pass, the AI adds its answer as the next turn. The AI answers each note in two layers of context:

1. **The setting:** the headings of the section the note is in, the note's paragraph (with any highlighted or struck words), and the paragraphs before and after it. This works like a system prompt. The AI reads more of the page when it needs to.
2. **The conversation:** every earlier turn, yours and the AI's. Each note keeps its own growing context.

You can change your latest turn with ✎ until the AI has answered it. Earlier turns stay as a record.

You do not need to click **Reviewed** before you reply. Sending a reply clears the note's status, so the note leaves **To review** and joins the AI queue. The AI's earlier answer stays in the conversation, with its status. When the AI answers your reply, the note gets a new status and goes back into **To review**.

### Open and closed notes

Each note has a header row:

| Item | What it does |
|---|---|
| ▾ / ▸ | Closes or opens the note. On a tall note, **Close note** at the bottom does the same, so you need not scroll back up. |
| Status (Fixed, Answered, Declined) | The AI's latest result. Click it to mark the note **Reviewed**; it then shows ✓. |
| 💬 N | On a closed note: the number of exchanges (your question and the AI's answer). Shown only from 2 exchanges, when the bar hides a conversation. |
| 🤖 | Queues the note for the AI, or takes it off the queue. With the pointer over the note, Ctrl+Shift+Enter or Cmd+Shift+Enter does the same. |
| ✎ | Edits your latest turn. |
| 🗑 | Deletes the note (**Remove strike** for a strike). |

A closed note is this one row, with the first words of the note in place of the conversation. The toolbar button **Close all** closes every note on the page; once all are closed, it reads **Open all**.

Some events open or close a note for you:

- Marking a note **Reviewed** closes it.
- A new answer from the AI opens it, so you see the answer.
- A change to the note's paragraph opens it, so you see the change.

The open or closed state is saved in the notes file, so every browser shows the same state.

The Esc key opens or closes the note under the pointer. Esc still closes the highlight popup and cancels typing first. A slider, checkbox or button that has the focus does not block Esc. When the pointer is not over a note, Esc does nothing to the notes, and the page gets the key. The one exception is the bottom of the window, where Esc hides or shows the toolbar (see [Toolbar](#toolbar)).

### Notes on slide decks

A slide deck has no room in its layout for notes. On a page that cannot scroll, or that hides whole slides, notes float above the page instead of joining the text flow, so they do not move the slide's content:

- ← and → move between slides, as they do without notes. ↑ and ↓ step through the notes, and bring up the slide of the note they reach. With the pointer or the focus in a scrolling panel of the page, such as the speaker notes, ↑ and ↓ scroll the panel instead. In a note's text box, ↑ and ↓ move the cursor until it reaches the start or end of the text; then they step, but only within the slide, because the box must stay on screen.
- A note appears below its paragraph, only while that paragraph is on screen. It also hides behind the deck's own overlays, such as a slide overview.
- Notes that would overlap stack below each other, so a note can sit some way below its paragraph. An orange **+** at the left of a paragraph marks the paragraph of the selected note: the note under the pointer, the note you are writing, or the note you last stepped to.
- A long note scrolls inside its card.
- To see what a note covers, slide the note away: drag it by its header row, footer or margins. Dragging across its text still selects the text. The note stays where you put it, also after a reload, because its position is saved in the notes file. Double-click the header row to put it back in its default place.
- A note that is open for editing has a grip row at the top (✥ Drag here to move). Drag it by that row; the text box keeps your text and the cursor. A new note keeps the place you give it when you save it. On a page that scrolls, an editor that floats above the page moves the same way, until it closes.
- To look under a note without moving it, move the pointer over it and press H. One note at a time disappears. Press H again, with the pointer anywhere, to bring it back. Hiding a note is temporary: the note stays in the step-through lists, stepping with ↑ or ↓ shows it again, and so does a reload. With the pointer off any note, H opens or closes the [Highlights panel](#highlights-panel).

The page decides this by itself when it loads. A note hides what is under it: drag it away, hide it with H, close it, or turn all notes off with N (see [Turn notes off and on](#turn-notes-off-and-on)).

### Hidden slides

You can hide a slide from a talk without deleting it. The deck steps over a hidden slide, and print and PDF leave it out. You can show it again at any time.

To hide or show a slide:

- In the deck's slide overview (G), click the eye on the slide's card. A hidden slide's card is dimmed and struck through.
- Or, on the slide itself, press X.
- To show every hidden slide again, click **Show all hidden slides** in the overview.

During the talk:

- ← → and Space step over hidden slides. Home and End go to the first and last slide that is not hidden.
- Slide numbers do not change. Links such as "Go to slide 28" still point to the right slide. The counter in the deck's toolbar shows a gap, for example 11 → 13.
- A hidden slide is still reachable on purpose: click its card in the overview, type its number and Enter, or follow a link to it. The counter then shows "(hidden)". Use this for backup slides that you show only when asked.

Where the list is kept:

- The list is saved in the notes file (`page.notes.js`), as `hidden` (slide ids) and `hiddenAt` (when the list last changed). It goes with the folder to any machine.
- It is saved like a note: Chrome writes it; Safari and Firefox use it but cannot change it.
- When two copies of the list meet, the newer list wins whole. So a slide that you showed again stays shown.
- The list holds slide ids, not numbers, so it stays correct when slides are added or moved. An id for a slide that no longer exists is ignored.

A link can override the list for one view: `talk.html?skip=s-14,d-2` hides those slides (by id) and ignores the saved list. The list cannot be changed while such a link is open; remove `?skip=` to change it.

The deck must support this. The notes code keeps the list and marks each hidden slide, but only the deck's own script decides which slide comes next. A deck takes part by asking `window.wmnSkip.has(id)` when it steps, and by listening for the `wmn-skip` event to redraw its overview. See [Limits](#limits).

### Highlights

Select text inside a paragraph. A popup appears with:

- four colours (yellow, green, blue, pink): highlight the text in that colour;
- **Note**: highlight the text and open a note that quotes it;
- **For AI**: highlight the text and queue it for the AI;
- **Strike**: cross the text out (see [Strike-through](#strike-through)).

A highlight does not need a note. A colour alone makes a plain highlight, with no card under the paragraph. You can add a note to it later (see below).

**The last colour is remembered**, as in Books on the Mac:

- Until you choose a colour the first time, a selection only opens the popup.
- After that, a new selection is highlighted at once in the last colour you chose, and the popup opens over it. In the popup, you can change the colour, add a note, choose **Strike** instead, or click **Delete**. Delete asks for no confirmation, because you have just made the highlight.
- Esc also deletes the new highlight, as long as its popup is still open. Once the popup has closed, Esc deletes nothing.
- Choosing a colour, for a new highlight or to recolour an old one, makes it the new default. Chrome keeps one default for every page you open from your disk.
- While notes are off (see [Turn notes off and on](#turn-notes-off-and-on)), a selection makes no highlight.

**Click a highlight** to open its popup again. There you can:

- change the colour;
- **Note** (or **Edit note**): add a note to the highlight, or edit its note;
- **For AI**: queue it for the AI;
- **Remove note**: remove the note and its conversation with the AI, and keep the highlight (only shown when the highlight has a note);
- **Delete**: remove the highlight and its note, after a confirmation.

On an older highlight's popup, Esc only closes the popup.

### Highlights panel

Press H, or click **Highlights (N)** in the toolbar, to open a list of all your highlights on the page, in page order. Highlights that are unattached come last and are greyed out. Each row shows the colour, the highlighted words, the start of the note (if any), the note's number and the section heading above it.

- **Filter by colour:** click a colour chip to show only that colour. Click more chips to show several colours. With no chip chosen, all colours show. The chips and the toolbar's step-through list follow each other: choosing **· Yellow** in the list chooses only the Yellow chip, **Highlights** or **All** clears the chips; one chosen chip sets the list to that colour, and none or several set it to **Highlights**.
- **Search:** type in the search box. The list keeps the highlights whose text contains what you typed, in any case, and marks the matches. The search covers the highlighted words, the note, and the rest of the note's conversation: your replies and the AI's replies. It does not cover the section heading or the rest of the paragraph. The row shows the conversation cut at 200 characters, so a match further on lists the row without a visible mark.
- **Go to a highlight:** click its row. The page scrolls to it (on a slide deck, it brings up the slide), and the highlighted words flash blue.
- **Copy:** copies the highlights now in the list, with their notes and section headings, as Markdown.
- **Close:** press H (outside the search box), click **×** or **Highlights (N)**, or press Esc in the search box. In the search box, H types an "h". While a note's text box is open, H does not open the panel; save or cancel the note first.

Strikes are not listed. To step through highlights instead, use the step-through list (see [Step-through](#step-through)).

### Strike-through

Select text, then click **Strike**. The words get a red line through them, and the strike is queued for the AI automatically. On its next pass, the AI deletes the words and marks the strike **Fixed**.

To remove a strike, click the struck words, then **Remove strike**. 🗑 on the strike's card does the same. The strike goes at once, and the toolbar shows **Undo** for 10 seconds.

### The AI queue

- Each note card has a 🤖 (**For AI**) button. The highlight popup has a **For AI** button. A queued card has a blue "For AI" tag.
- Each note card shows its number (**#3**) in the header. To name notes to the AI, give their numbers: "address #3 and #5". A click on the number copies the note's id. A note keeps its number for good; numbers of deleted notes are not reused.
- The toolbar shows `For AI: N`, with **All for AI** to queue every open item and **Clear** to empty the queue.
- When the AI has dealt with an item, the card shows a status and adds the AI's reply as the next turn:
    - **Fixed**: the AI changed the page.
    - **Answered**: your note was a question, and the reply answers it.
    - **Declined**: the AI made no change, and the reply says why.
- **Hide resolved** hides the cards that have a status.
- Click 🤖 on a resolved card to reopen it, or **Reply to AI** to ask a follow-up question.

### Step-through

Use the list and the ◀ ▶ buttons in the toolbar to move from item to item in page order. Each step scrolls to the item and flashes it. The position shows as, for example, `3/12`. The list has these choices:

| Choice | Items it visits |
|---|---|
| All | Every note, highlight and strike. |
| Highlights | Every highlight (not strikes); the highlighted words flash blue. Shown only when the page has highlights. |
| · Yellow, · Green, · Blue, · Pink | The highlights of one colour. Each is shown only while that colour is in use. |
| For AI | The notes, highlights and strikes in the AI queue. |
| To review | The AI's results (Fixed, Answered, Declined) that you have not yet marked **Reviewed**. |
| Text changed | The notes whose paragraph text changed while the note was neither queued nor resolved. The card shows the change: removed words struck through, new words underlined. While the pointer is over the note or the paragraph, the new words are marked in the page. The comparison is by whole words and is approximate; words inside formulas are not marked in the page. |

Click **Reviewed** on a card to take it off both review lists.

The ← and → keys do the same as ◀ and ▶, so you do not need the toolbar on screen. Each step shows the list and the position at the top of the screen, for example "To review: 3 / 12". The keys do nothing while you type in a note or a text field. They also stay with the page while a slider, or any control inside an interactive widget, has the focus; click elsewhere on the page to get them back.

A page can use the arrow keys itself. While the notes use the keys, the page does not get them. Click the **← → notes** switch in the toolbar to give the keys back to the page; it then reads **← → page**. The page remembers the switch. A slide deck has no switch, because there ← → always change slides and ↑ ↓ step through the notes (see [Notes on slide decks](#notes-on-slide-decks)).

Interactive widget blocks are never flagged as "Text changed", because their text can change on every load.

### Toolbar

The toolbar sits at the bottom of the window, as wide as the page's text column. When its buttons do not fit on one line, it takes a second line. Empty space at the end of the page keeps the toolbar from covering the page's last lines.

To hide the toolbar, move the pointer to the bottom of the window (over the toolbar) and press Esc. To show it again, press Esc with the pointer near the bottom of the window. The page remembers the choice. From left to right the toolbar shows:

1. the number of notes and highlights;
2. **Highlights (N)**, which opens the [Highlights panel](#highlights-panel) (only when the page has highlights; H does the same);
3. the step-through list, ◀, the position, ▶, the **← → notes** / **← → page** switch (not on a slide deck), and **Close all** / **Open all**;
4. the AI queue count, **All for AI** and **Clear**;
5. **Hide resolved** (only when a card has a status);
6. **N unattached** (only when some items lost their paragraph);
7. **Notes off**, which turns off everything the notes add to the page (see [Turn notes off and on](#turn-notes-off-and-on));
8. the sync state.

### Turn notes off and on

Press N to turn all notes off, and N again to turn them on. The key works with the pointer anywhere, but not while you type in a text box. On a page that uses N itself, such as an interactive whose N goes to the next step, N stays with the page: press Shift+Alt+N (Shift+Option+N on a Mac) instead. Shift+Alt+N works on every page. A page uses N when one of its elements has N in `aria-keyshortcuts` ("N ArrowRight"; "Shift+N" does not count), or has `data-page-keys="n"`. **Notes off** in the toolbar does the same; while notes are off, a button also appears when you move the pointer to the bottom-left corner of the window.

Notes off removes everything the notes add to the page: the toolbar, the banner, the cards, the highlights, the **+** button and the selection popup. The page's own keys work as if the notes were not there, and the layout returns to the original. Use this to present, or to work on the page. The page remembers the setting. The notes file does not change.

With a note's text box open, N does not switch until you save or cancel the note.

H comes before the page's own use of the key, and so does N on a page that does not declare it (see above), so a page should not use H, and should declare N if it uses it (reveal.js, for example, uses H for the previous slide; the arrow keys still work there). In the `world_models` decks, O opens the speaker notes. Browser shortcuts such as Cmd+N and Cmd+H are not available to the notes, because a browser never passes them to a page.

### Sync

The sync state reads **✓ Synced** when the file on disk matches the page. A red warning says what is wrong. It also says what a click on it will do: choose the folder, let Chrome write the file again, or retry a failed write. Until then, the browser keeps your changes and writes them on the next successful sync.

The page reads the notes file again whenever its tab comes back into view. If the file and the page both changed, they are merged item by item, and the newer version of each item wins. Deleted items stay deleted: the file keeps their ids in a `deleted` list.

### When the page changes

- **A paragraph is edited:** its notes follow it.
- **A paragraph is deleted:** its notes move to the **N unattached** panel. Click **Reattach** on one, then click the paragraph to attach it to.
- **Stepping reaches unattached notes too.** The step-through lists (All, To review, For AI, a colour) count them, and put them after the notes on the page. Stepping to one opens the **N unattached** panel at its card, so that you can review it there.
- **A highlight's words are gone:** the highlight is unattached too, unless the AI resolved it. Fixing a passage is expected to change its words.
- **A paragraph is split in two:** the note stays with the part that shares the most words with the old text.

To move notes to another version of a page (for example a rewrite), copy `a.notes.js` to `b.notes.js` and open `b.html` in Chrome.

## Work with an AI

1. Queue the items you want handled: 🤖 on each card, **For AI** in a highlight's popup, or **All for AI** in the toolbar.
2. Check that the page shows **✓ Synced**, or close the tab.
3. Ask the AI, for example: "Resolve the queued notes on page.html."
4. When the AI is done, reload the page. Choose **To review** in the step-through list and step through the results with → or ▶. For each result, click **Reviewed** to accept it, or **Reply to AI** to correct it or ask a follow-up question.
5. Choose **Text changed** and check any paragraph the AI changed without a queued note.

The AI follows the "Resolving notes" section of `SKILL.md`. In short, it:

- lists the queue with `resolve_notes.py`;
- edits the HTML but never the notes code inside it;
- records each outcome with `resolve_notes.py mark`, and never edits `page.notes.js` by hand;
- reports what it did, note by note.

### Notes that ask for a figure

A note can ask for a new figure, or for a change to an existing one ("Regenerate the panel with a camera"). Interactive illustrations are created with the `/design` command of Claude Code (a command, not a skill). For a static figure, the AI uses the `gpt-image-bridge` skill if Claude Code runs with it. Otherwise, the AI declines the note or offers an SVG figure instead.

1. The AI writes the prompt and saves it as a file next to the other figure prompts.
2. The AI checks each image against the prompt and the page, and draws it again if the image is wrong. It draws at most three times.
3. The AI saves each image as a new file and links the page to that file. It never overwrites or deletes an existing figure. A changed figure gets a new name, for example `-v3`.
4. The AI adds the figure to the page with a caption and alt text, and marks the note `fixed`.

Review the figure on the page as you review other results. To ask for changes, use **Reply to AI**.

## Scripts

All scripts are in `~/.claude/skills/html-notes/scripts/`. They run with plain `python3`. If that Python has no `playwright` package, the scripts that need it start again with `/opt/miniconda3/bin/python`.

| Script | What it does |
|---|---|
| `add_notes.py page.html` | Adds or updates the notes code in the page, and creates an empty notes file if there is none. It does not rewrite a page that is already current. `--remove` takes the code out. `--banner "<html>"` changes the banner at the top, and `--banner ""` leaves it out. Without `--banner`, a page keeps the banner it has. |
| `add_notes.py --all FOLDER` | Updates every page in the folder and below that has notes. `--check` only lists the out-of-date pages. |
| `check_notes.py page.html` | Adds the notes code if the page has none, or updates an old copy, then loads the page in headless Chrome and WebKit (Safari's engine). It reports the toolbar, the counts of notes, highlights, queued and resolved items, the number of hidden slides, the cards shown, and any page errors. |
| `resolve_notes.py page.html list` | Lists the queued items, each with its paragraph, its words (for a highlight or strike) and the whole conversation. `--all` lists every item. |
| `resolve_notes.py page.html queue all` | Queues every open item. `queue ID …` queues the named items. |
| `resolve_notes.py page.html mark ID STATUS "reply"` | Adds the AI's turn to the conversation and records the outcome. STATUS is `fixed`, `answered` or `declined`. The script sets the timestamps so that the browser does not overwrite the change, and opens the note. |
| `resolve_notes.py page.html delete ID …` | Deletes items and records their ids in `deleted`. Use it only when the reader asks. |
| `test_highlights.py` | Runs the feature tests (126 checks) in headless Chrome on a throwaway page. Run it after changing the notes code. |

## Put a page on a web server

Copy these files to the same folder on the server:

- `page.html`;
- `page.notes.js`, with its name unchanged;
- any folders the page uses for images, for example `assets/`.

On a server, the notes are for reading. Chrome saves notes only to a folder on your own computer. To add notes, work on the local copy, then upload `page.notes.js` again.

If the notes do not appear:

- **No toolbar:** the notes code does not run. A file previewer may show the page without running its scripts, or the server may block inline scripts (a Content-Security-Policy header).
- **The toolbar shows 0 notes:** the notes file did not load. Check its name and folder. Also check that the server does not send `.js` files with the wrong type together with the `X-Content-Type-Options: nosniff` header.
- **The browser console** (Cmd+Option+J in Chrome) names the cause.
- **Old notes after an upload:** force a reload with Cmd+Shift+R.

## Limits

- **What notes attach to:** the blocks `p`, `li`, `dt`, `dd`, `h1`–`h6`, `figure`, `table`, `pre`, `blockquote`, and the classes `.eq`, `.note`, `.diffnote` and `.widget`, inside `<main>` if the page has one. To support other blocks, add them to `BLOCKS` in `assets/notes-layer.html` and run `add_notes.py` on the page again.
- **One block per highlight:** a highlight or strike stays inside one block. A selection that runs into the next block is cut at the end of the first.
- **No partial formulas:** you cannot select part of a formula. A highlight around inline math covers it. To comment on an equation, add a note to it.
- **Notes cover the slide:** on a slide deck, a note hides what is under it. Drag it away, close it, or turn notes off. **Notes off** (N) also removes the notes before you present.
- **Hidden blocks:** to reach a note on another slide, step-through presses the deck's own arrow keys. If a deck does not change slides that way, the note stays out of reach, and a message says so.
- **Hidden slides need the deck's help:** the notes code keeps the list and print leaves the slides out, but a deck steps over them only if its script asks `window.wmnSkip.has(id)`. `deck-html/talk.html` does. In a deck that does not, the list has no effect on the arrows.
- **Page structure:** the page needs `</head>` and `</body>` tags. HTML fragments are refused.

## Suggested features to implement (TODO)

1. **Notes on any slide text.** Text in a plain `<div>` or inside an SVG cannot take a note. Decks use both.
2. **Manual override for deck detection.** A page wrongly treated as a deck, or the reverse, cannot be corrected.
3. **Undo for notes and highlights.** Deleting a strike has Undo and no dialog. Notes and highlights still use a confirmation dialog.
4. **Clear out old deleted ids.** The `deleted` list grows by one id per deletion. Ids older than about 30 days could be dropped, once every tab has synced.
5. **Choose the open/close key.** Esc opens and closes notes; a setting could let the reader pick another key.
6. **Export the notes** as a Markdown report: each item with its paragraph, your note and the AI's reply. The notes file already holds this text. (The highlights panel's **Copy** already does this for highlights.)
7. **Search and filter notes:** the highlights panel searches highlights and filters them by colour. Notes without a highlight cannot be searched yet, and nothing filters by status.8. **Highlights across blocks.** One selection could make one linked highlight per block, instead of being cut at the first block's end.
9. **Local server mode** (deferred by the author on 2026-10-21): a small local server writes the notes file, so there is no folder dialog and saving also works in Safari and Firefox.
10. **Shared notes** (deferred by the author on 2026-10-21): several readers add notes to the same page.
11. **Search across pages:** a script that searches the notes files of every page in a folder, by colour and by text, and prints or writes an index of the matches.
