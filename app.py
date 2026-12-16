# Welcome! This app ranks campus shuttle stops based on crowd counts using a merge sort algorithm. By showing a step-by-step visualization of the sorting process, it helps users understand how merge sort works while also providing a practical tool for prioritizing shuttle stops!
import os
import gradio as gr

MAX_STOPS = 15 # This limits the number of stops the user can enter so the steps don't get too long for them to understand


def read_stops(text):
    # This function processes the user's input text and returns a list of (stop_name, crowd_count) tuples.
    # The function gives back 1. stops: the list of stops (empty if something went wrong), and 2. error_message: which notes what went wrong (empty if everything was ok).
    if text is None or text.strip() == "":
        return [], "Please enter at least one stop."

    stops = [] # I keep valid stops here as (name, count) tuples... 
    seen_names = {} #...and remember them so I can catch duplicates

    # This portion of the code reads each line of the user's input and checks it for errors (see README Preconditions for details)
    for line_number, line in enumerate(text.splitlines(), start=1):
        if line.strip() == "":
            continue  # I skip blank lines since they're not stops
       
        #Splits the line at the comma to get the stop name and crowd count
        parts = line.split(",")
        if len(parts) != 2:
            return [], "Line " + str(line_number) + ": use exactly one comma: name, crowd count."
        name = parts[0].strip() # Users might put spaces around the comma, so I strip whitespace from both parts
        count_text = parts[1].strip()
        
        #In this block, I check both the stop name and crowd count for errors, returning an explanatory error message if something is wrong...
        if name == "":
            return [], "Line " + str(line_number) + ": stop name cannot be empty." # Note, I added the "Line X" prefix to my error messages so the user can find the problem in their input (Abstraction!)
        if not count_text.isdecimal():
            return [], "Line " + str(line_number) + ": crowd count must be a whole number of 0 or more."
        if seen_names.get(name.lower()) is not None: #I use lowercase names so different capitalizations of the same name are treated as duplicates
            return [], "Line " + str(line_number) + ": this stop name was already entered."
        seen_names[name.lower()] = line_number

        #If there's no error, I save the given stop as a tuple and limit the list so the steps don't get too long for the user to understand
        stops.append((name, int(count_text)))
        if len(stops) > MAX_STOPS:
            return [], "Enter at most " + str(MAX_STOPS) + " stops."
    if len(stops) == 0:
        return [], "Please enter at least one stop."
    return stops, ""

def add_step(steps, action, left, right, merged, caption):
    # This function adds a step to the steps list, which is used to display the processing steps in the UI.
    steps.append({
        "action": action,
        "left": left[:],
        "right": right[:],
        "merged": merged[:],
        "caption": caption
    })

def merge_sort(stops, steps):
    # I stop splitting when a group has 1 or 0 stops, since a single stop is already sorted, and I return a copy of the list so I don't modify the original list in place
    if len(stops) <= 1:
        return stops[:]

    # I divide the group in half and recursively sort each half, adding steps to the steps list to show the process
    middle = len(stops) // 2
    add_step(steps, "split", stops[:middle], stops[middle:], [],
            "Split this group into two halves.")

    # Uses the same function to sort each half before merging them
    left = merge_sort(stops[:middle], steps)
    right = merge_sort(stops[middle:], steps)    
        
    merged = []
    i = 0 # Points to the next stop in the left group
    j = 0 # Points to the next stop in the right group
    while i < len(left) and j < len(right):
        # I compare the next stops in each group and choose the one with the higher crowd count to add to the merged list (+ showing the steps in the UI)
        add_step(steps, "compare", left[i:], right[j:], merged,
                "Compare " + left[i][0] + " (" + str(left[i][1]) + ") with " +
                right[j][0] + " (" + str(right[j][1]) + ").")

        # I take the busier stop first, and if the counts tie, I take the left stop first. This keeps equal stops in their original order (stable)!
        if left[i][1] >= right[j][1]:
            chosen = left[i]
            if left[i][1] == right[j][1]:
                    reason = "The counts tie, so take the left stop first."
            else:
                    reason = "It has the higher crowd count."
            i += 1
        else:
            chosen = right[j]
            reason = "It has the higher crowd count."
            j += 1
        # Below adds the chosen stop to the merged list and records the step in the steps list
        merged.append(chosen)
        add_step(steps, "place", left[i:], right[j:], merged,
                "Place " + chosen[0] + " next. " + reason)

    # When one group runs out of stops to compare, I add the remaining stops from the other group to the merged list (+ showing the steps in the UI)
    while i < len(left):
        chosen = left[i]
        i += 1
        merged.append(chosen)
        add_step(steps, "place", left[i:], right[j:], merged,
                "The right group is empty. Place " + chosen[0] + " next.")
    while j < len(right):
        chosen = right[j]
        j += 1
        merged.append(chosen)
        add_step(steps, "place", left[i:], right[j:], merged,
                "The left group is empty. Place " + chosen[0] + " next.")
    return merged # Returns the now ranked group to the previous level of recursion (or to the start_sort function if this was the top-level call)


def bars(stops, colour, max_count, first_yellow=False, last_green=False,
         all_green=False):
    if len(stops) == 0:
        return "(none yet)\n"
    result =""
    for i in range(len(stops)):
        symbol = colour # I start with th given colour, then highlight a stops that's being compared, a stop just placed, or all stops in the final ranking
        if first_yellow and i == 0:
            symbol = "🟨"
        elif last_green and i == len(stops) - 1:
            symbol = "🟩"
        if all_green:
            symbol = "🟩"
        # I chose to scale the length of the bar (1-9 symbols) so the user can see the relative crowd counts with a quick look (I'm a visual learner!)
        length = 1+ int(8 * stops [i][1] / max_count)
        result += symbol *length + "  " + stops[i][0] + " (" + str(stops[i][1]) + ")\n"
    return result


def show_step(steps, position):
    step = steps[position]
    # I use the largest final count to keep the bar scale consistent across all steps
    max_count = 1
    for stop in steps[-1]["merged"]:
        if stop[1] > max_count:
            max_count = stop[1]
    result = "STEP " + str(position + 1) + " OF " + str(len(steps)) + "\n"
    result += step["caption"] + "\n\n"
    # Displays the left and right groups being compared, and the merged group so far, using the bars function to show the relative crowd counts visually
    if step["action"] != "done":
        comparing = step["action"] == "compare"
        result += "LEFT GROUP\n" + bars(step["left"], "🟦", max_count,
                                          first_yellow=comparing) + "\n"
        result += "RIGHT GROUP\n" + bars(step["right"], "🟦", max_count,
                                           first_yellow=comparing) + "\n"
    # I changed the heading for this last step, so "FINAL RANKING" is displayed instead of "MERGED SO FAR" when the sorting is done
    # Merged stops are white, except the stop just placed (green) on a "place" step, and every stop is green on the final "done" step, so the user can see which stops were placed last and which stops are in their final ranking
    title = "FINAL RANKING\n" if step["action"] == "done" else "MERGED SO FAR\n"
    result += title + bars(step["merged"], "⬜", max_count,
                           last_green=step["action"] == "place",
                           all_green=step["action"] == "done")
    return result


def ranking_text(ranked):
    # I list every stop in its final ranking, and then note which stop has the highest crowd count (or if there's a tie)
    result = ""
    for i in range(len(ranked)):
        result += str(i + 1) + ". " + ranked[i][0] + ": " + str(ranked[i][1]) + " people\n"
    # Made sure to handle ties for the busiest stop, since the user might want to know if there's more than one stop that should get priority for an extra shuttle
    tied = []
    for stop in ranked:
        if stop[1] == ranked[0][1]:
            tied.append(stop[0])
    if len(tied) == 1:
        result += "\nExtra shuttle priority: " + tied[0] + "."
    else:
        result += "\nBusiest stops tied: " + ", ".join(tied) + "."
    return result


def start_sort(text):
    # I check the input before sorting and return an error message if invalid, otherwise I sort the stops and return the first step of the process, the final ranking, and the list of steps for navigation
    stops, error = read_stops(text)
    if error != "":
        return error, "", [], 0
    steps = []
    ranked = merge_sort(stops, steps)
    # I added one last step so the user can see the final ranking!
    add_step(steps, "done", [], [], ranked,
             "Sorting complete. The busiest stop is first.")
    return show_step(steps, 0), ranking_text(ranked), steps, 0


def next_step(steps, position):
    # This stops the button from moving past the LAST saved step
    if len(steps) == 0:
        return "Click Sort Stops first.", position
    if position < len(steps) - 1:
        position += 1
    return show_step(steps, position), position


def previous_step(steps, position):
    # This stops the button from moving before the FIRST saved step
    if len(steps) == 0:
        return "Click Sort Stops first.", position
    if position > 0:
        position -= 1
    return show_step(steps, position), position

# This section is the Gradio interface, which allows the user to input stops, sort them, and navigate through the sorting steps...all on one page!
with gr.Blocks() as app:
    # Markdown displays the title and instructions for the user, and the Textbox allows them to input stops in the specified format
    gr.Markdown("# Shuttle Stop Crowd Ranking")
    gr.Markdown("Enter one stop per line as **name, crowd count**. This ranks stops for an extra shuttle, not a driving route.")
    
    # This is where the user inputs the stops they want to rank, and I decided to include 3 sample stops for demonstration purposes
    stop_input = gr.Textbox(label="Stops", lines=5,
                            value="Goodes Hall, 35\nStauffer Library, 24\nWest Campus, 12")
    sort_button = gr.Button("Sort Stops")
   
    # I put the colour key right above the steps so users can easily check what each colour represents
    gr.Markdown("**Legend:** · 🟦 Current Group · 🟨 Comparing · 🟩 Just Placed / Final Ranking · ⬜ Placed Earlier in this Merge · ")
    picture = gr.Textbox(label="Merge Sort Steps", lines=17, interactive=False)
    
    # Puts the buttons in a row so they look clean and user-friendly
    with gr.Row():
        previous_button = gr.Button("Previous Step")
        next_button = gr.Button("Next Step")
    # This textbox displays the final ranking of stops and which stop(s) should get priority for an extra shuttle. The user can't edit this textbox (interactive=False) since it's just for displaying results
    ranking = gr.Textbox(label="Final ranking and shuttle priority", lines=6,
                         interactive=False)
    saved_steps = gr.State([])
    step_number = gr.State(0)

    # When the user clicks the "Sort Stops" button, it calls the start_sort function with the user's input
    # The outputs are: the steps display, the final ranking, the saved steps for navigation, and the current step number
    sort_button.click(start_sort, inputs=stop_input,
                      outputs=[picture, ranking, saved_steps, step_number])
    
    # The "Previous Step" and "Next Step" buttons call the previous_step and next_step functions, respectively, allowing the user to navigate through the saved steps of the sorting process
    # They output the updates steps display and the current step number
    previous_button.click(previous_step, inputs=[saved_steps, step_number],
                          outputs=[picture, step_number])
    next_button.click(next_step, inputs=[saved_steps, step_number],
                      outputs=[picture, step_number])

# Finally, this launches the Gradio app on my specified server name and port
if __name__ == "__main__":
    # Render provides a port when the app is deployed on Render, so I use that if it's available, otherwise I default to port 7860 for local testing
    app.launch(server_name="0.0.0.0", server_port=int(os.environ.get("PORT", 7860)))

# Thanks for exploring my code! I hope you find it useful for ranking shuttle stops based on crowd counts!