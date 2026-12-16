# Shuttle Stop Crowd Ranking

## Chosen Problem
We have a list of campus shuttle stops with crowd estimates (stop_name, crowd_count), and we need an app to decide which stop is the busiest so we know where to send an extra shuttle. The output of this app will be to show the ranked list and visualize how the ordering changes step-by-step as the sorting algorithm runs.

## Chosen Algorithm
The app uses Merge Sort to rank all of the stops by crowd count, from the highest count to the lowest. Merge Sort works by dividing the stops into smaller groups, and then it'll compare and merge those into a ranked list. This algorithm is especially suitable for this task since its worst-case running time is O(n log n), and it's stable, so if there are stops with equal crowd counts, it'll keep their original order. As well, the data doesn't need to be pre-sorted. The app only needs a name and a non-negative whole-number crowd count for each stop and checks the input before sorting. During the simulation, it highlights the stops being compared and shows how the groups are merged.

## Preconditions
Merge Sort doesn't need the data pre-sorted. Each non-blank line uses the format stop_name, crowd_count (ex. Goodes Hall, 35). The app only requires a valid input, and I've ensured that it checks for those before sorting. These include: there can only be 1-15 stops with non-blank names that contain no commas and are unique (regardless of capitalization, ex. Goodes Hall and goodes hall count as the same name), and crowds must be whole numbers of 0 or more. Any blank lines that the user's left between their stop inputs are ignored, though an input with no stops creates an error. When the user clicks the 'Sort Stops' button, the app checks every entry before calling the Merge Sort. So then, if it finds an error, the app shows a message that names the line (ex. "Line 2: crowd count must be a whole number of 0 or more"). An empty input and too many stops receive general error messages. In the case of an error, the app would then clear the previous ranking and steps and doesn't start a new simulation.

## What the user sees during the simulation
- All "stop bars" made up of square emojis in a line, with the length scaled by crowd count
- Blue bars: the stops in the current left and right groups
- Yellow bars: the next stop from each group being compared
- Green bar: the stop that was just added to "Merged so far." All bars turn green on the final step
- Light grey bars: stops placed earlier in the current merge
- Step number and caption: show where the user is in the Merge Sort process and clearly explains what happened in each step in a brief English caption
- Final ranking below: shows the stop order and extra shuttle priority stop, which can still be seen unchanged while the user moves through the steps


## Demo video/gif/screenshot of test
How to use it:
1. Type one stop per line as "name, crowd count" (ex. "Goodes Hall, 35") or click  ________
2. Click ________
The final ranking, and a shuttle recommendation appear below

## Problem Breakdown & Computational Thinking

### Decomposition
1. Step 1 — Make sense of what the user typed: The app can't sort text, so `read_stops` goes through each line, checks that the name isn't blank and the crowd count is a whole number, and turns every good line into a `(name, count)` pair. If something's wrong, it sends back an error message (naming the line when there is one) and the sort never starts, because there's no point sorting bad data.

2. Step 2 — Break the long list into short pieces: Merge Sort's first move is to split the stops into a left group and a right group, and keep splitting until every group has just one stop. A group of one is already "sorted", which is what makes the rest work. `add_step` saves a snapshot every time this happens so I can replay it later.

3. Step 3 — Combine the two groups the right way: To merge two sorted groups, I only ever need to look at the first stop in each one and pick the one with the higher crowd count. If the counts are tied, I take the left stop first so that stops keep their original order.

4. Step 4 — Deal with the leftovers: Eventually one group runs out before the other. Whatever's left in the other group is already in order, so I place those stops straight into the merged list. Each comparison and placement is saved as a step, too.

5. Step 5 — Turn the saved steps into a display for the user: `start_sort` adds a final `"done"` step, then `show_step` and `bars` draw each saved step as colour-coded bars, and the Previous and Next buttons let the user move through them at their own speed.

6. Step 6 — Answer the problem's question!: The whole point was deciding where to send an extra shuttle, so `ranking_text` shows the final order and names the busiest stop (or the tied stops).

### Pattern Recognition
Merge sort repeats the same splitting and merging process for each group, dividing a group of stops into two smaller groups. During each merge, it repeatedly compares the first remaining stop in each group and places the stop with the higher crowd count next. Note that it doesn't "swap" stops in place. If the counts are equal, it places the stop from the left group next first to keep their original order.

### Abstraction
In addition to practically choosing where to send an extra shuttle, my intention with this app was to make Merge Sort easier for users to understand. For clarity, I represent each stop using only its name and crowd count, since crowd size determines where an extra shuttle is needed. I'm a visual learner, so I chose simple bars to represent each stop's crowd size, with a longer bar meaning more people. Using colours means users don't have to read the code to see which groups are being split or merged (blue), which two stops are being compared (yellow), and which stop was just placed (green). A caption in English clearly explains each step. I leave out locations and driving routes since this app ranks stops rather than planning out the shuttle's path. I also left out more complicated internal details (like the recursion stack, index calculations, and the temporay copies of each half), as I believe they could confuse a beginner and don't help explain the ranking.

### Algorithm Design
- Input: The user enters one name, crowd count pair per line in the Gradio textbox (pre-filled with sample stops) and clicks Sort Stops to start. read_stops checks the text and turns valid entries into (stop_name, crowd_count) tuples with non-negative whole number counts. If the entry is invalid, it returns an error message.
- Processing: start_sort shows a helpful error message if validation fails. For valid inputs, it runs merge_sort, which sorts the stops in descending order (busiest first, breaking ties left-first) and calls add_step to save snapshot copies of each split, compare, and place step, and ending it off with a "done" step.
- Output: show_step formats each saved step with a caption and colour-coded bars (blue, yellow, green, and grey/white), scaled proportionally to crowd count, for the current groups and merged progress. The user-friendly "Previous" and "Next" buttons help users move between each of the steps. Finally, ranking_text displays the final ordered ranking and where the extra shuttle should be sent.

### Flowchart

## Steps to Run

## Render Link

## Testing & Verification

## Author & AI Acknowledgment
- Also for my AI use, please explain that I wrote the code in the VS Studio platform. There is an AI chat available on the side, but I specifically chose not to ask it to write code for me. For code related clarifications, I asked Gemini, as cited, as I found I could be more clear with the limits of how much help I wanted. Importantly as I was writing the code, it became much more complicated than I originally thought, and as I was writing it in VS Code, it would autofill what the next step could be based on my logic. This was very helpful for structuring, and honestly inspired me to use more complex pieces of code with the suggestions. note, when writing some code, especially comments, VS would autofill answers, however I believe these are built off of my logic and ok to accept, and this use is different rather than simply generating code from a prompt.