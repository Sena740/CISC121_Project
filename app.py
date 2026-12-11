import gradio as gr
import html
import time
import random
import os

max_kg = 100.0  # Maximum weight limit for the item
max_lb = 220.0  # Maximum weight limit in pounds
max_items = 20  # Maximum number of items allowed

def item_check(label, weight, unit, fragility):
    if label.strip() == "":                                          # Checks if the label is empty
        return "Please enter a name for the item."
    
    try:                                                             # Converts the weight to a float and checks if it's a valid number
        weight = float(weight)                          
    except ValueError:
        return "Please enter a valid number for weight."
    
    if unit == "kg":                                                 # Sets the weight limit based on the unit (kg or lb)
        cap = max_kg
    else:
        cap = max_lb
    if weight <= 0 or weight > cap:                                  # Checks the weight is above 0 and under the limit
        return f"Weight must be more than 0 and at most {max_kg} kg ({max_lb} lb)."
    
    weight = round(weight, 2)                                        # Rounds the weight to 2 decimal places

    item_info = {"label": label, "weight": weight, "unit": unit, "fragility": fragility}
    return item_info

def lb_to_kg(weight, unit):                                          # Converts weight from pounds to kilograms if the unit is "lb"
    if unit == "lb":
        return round(weight * 0.453592, 2)
    return weight

def priority_score(item, sort):                                      # Calculates a priority score for an item based on its weight and fragility. The score is used to determine the order of items when sorting.
    w = lb_to_kg(item["weight"], item["unit"])
    sturdiness = 6 - item["fragility"]                               # sturdy items (fragility 1) get 5, fragile (5) get 1

    if sort == "Weight first":                                       # If sorting by weight, the score is calculated as weight in kg multiplied by 1000 plus the sturdiness value.
        return round(w * 1000 + sturdiness, 2)
    else:                                                            # If sorting by fragility, the score is calculated as sturdiness multiplied by 1000 plus the weight in kg.
        return round(sturdiness * 1000 + w, 2)

def merge_sort(arr, highest_first, steps, full, start):              # This is where the merge sort algorithm is implemented.
    if len(arr) > 1:
        mid = len(arr) // 2
        left = arr[:mid]
        right = arr[mid:]

        # The left half starts where this piece starts, the right half "mid" places later
        merge_sort(left, highest_first, steps, full, start)
        merge_sort(right, highest_first, steps, full, start + mid)

        i = j = k = 0
        while i < len(left) and j < len(right):
            # RECORD: picture of the whole list right now
            picture = full[:start] + arr[:k] + left[i:] + right[j:] + full[start + len(arr):]
            pos_left = start + k                        # where left[i] is in the picture
            pos_right = start + k + (len(left) - i)     # where right[j] is in the picture
            steps.append({"bars": picture, "compare": (pos_left, pos_right),
                          "range": (start, start + len(arr))})

            if highest_first:
                left_goes_first = left[i]["score"] >= right[j]["score"]
            else:
                left_goes_first = left[i]["score"] <= right[j]["score"]

            if left_goes_first:
                arr[k] = left[i]
                i += 1
            else:
                arr[k] = right[j]
                j += 1
            k += 1

        while i < len(left):
            arr[k] = left[i]
            i += 1
            k += 1
        while j < len(right):
            arr[k] = right[j]
            j += 1
            k += 1

        for n in range(len(arr)):                                    # Put the merged piece back into the whole list
            full[start + n] = arr[n]

        # RECORD: this piece is now merged
        steps.append({"bars": list(full), "compare": None,
                      "range": (start, start + len(arr))})

def show_list(items):                                                # Turns the list of items into numbered, lined-up text
    if len(items) == 0:
        return "No items yet."

    width = 0                                                        # Find the longest name, so every name gets padded to that width
    for n in range(len(items)):
        if len(items[n]["label"]) > width:
            width = len(items[n]["label"])

    text = ""
    for n in range(len(items)):                                      # Loop through each item in the list and format its details into a string
        item = items[n]
        weight_text = f"{item['weight']:.2f} {item['unit']}"
        text += f"{n + 1:>2}. {item['label']:<{width}}  - {weight_text:>9},  fragility {item['fragility']}\n"
    return text


def add_item(items, name, weight, unit, fragility):                  # Adds a new item to the list after performing various checks and validations
    if len(items) >= max_items:                                      # Stop if the list is full
        return items, "Error: the list is full (20 items max).", show_list(items), name, weight

    result = item_check(name, weight, unit, int(fragility))

    if type(result) == str:                                          # item_check gives back text if something is wrong
        return items, result, show_list(items), name, weight

    items = items + [result]                                         # Otherwise it's a valid item, so add it
    return items, f"Added {name}.", show_list(items), "", ""

def remove_item(items, number):                                      # Removes an item from the list based on the provided item number after performing various checks and validations
    if len(items) == 0:                                              # Nothing to remove
        return items, "Error: the list is empty.", show_list(items), number

    try:                                                             # The item number must be a whole number
        number = int(number)
    except ValueError:
        return items, "Error: please enter an item number (for example 3).", show_list(items), number
    
    if number < 1 or number > len(items):                            # The item number must exist in the list
        return items, f"Error: there is no item {number}. Choose 1-{len(items)}.", show_list(items), number

    removed = items[number - 1]                                      # Remove it (list numbers start at 1, Python positions start at 0)
    items = items[:number - 1] + items[number:]
    return items, f"Removed {removed['label']}.", show_list(items), ""


def clear_all():                                                     # Clears the entire list of items
    return [], "List cleared.", show_list([])

RANDOM_NAMES = ["Books", "Lamp", "Mirror", "Plates", "Pillows", "Laptop", "Shoes",              # Random names for generating random items
                "Microwave", "Plant", "Towels", "Kettle", "Monitor", "Glasses",
                "Blanket", "Speaker", "Vase", "Clothes", "Rice cooker", "Toolbox", "Chair"]

def generate_random(count):                                          # Generates a specified number of random items with random weights, units, and fragility levels.
    new_items = []
    for n in range(int(count)):
        unit = random.choice(["kg", "lb"])
        if unit == "kg":
            weight = random.uniform(0.5, 50)
        else:
            weight = random.uniform(1, 110)
        name = random.choice(RANDOM_NAMES)
        fragility = random.randint(1, 5)

        item = item_check(name, weight, unit, fragility)             # Check the generated item for validity and add it to the list if valid
        new_items.append(item)

    return new_items, f"Generated {int(count)} random items.", show_list(new_items)

def draw_frame(step, n, total, comparisons, finished):               # Draws a visual representation of the current step in the sorting process, including the current state of the bars, comparisons made, and whether the sorting is finished.
    return (
        f"<div style='max-width:900px; margin:0 auto; text-align:center'>"
        f"<p><b>Step {n + 1} of {total}</b> &nbsp;|&nbsp; Comparisons: {comparisons}</p>"
        f"<p style='font-size:13px'>Grey = waiting &nbsp; Blue = being merged &nbsp; "
        f"Yellow = being compared &nbsp; Green = sorted</p>"
        + draw_bars(step, finished)
        + "</div>"
    )


def sort_items(items, sort_by, mode, show_unit, speed):              # Sorts the items in the list based on the specified criteria
    if len(items) == 0:
        yield "Error: the list is empty. Add some items first.", ""
        return

    to_sort = []                                                     # Copy each item and give it a score (copy so "Remove" numbers don't change)
    for item in items:
        new_item = dict(item)
        new_item["score"] = priority_score(new_item, sort_by)
        to_sort.append(new_item)

                                                                     
    full = list(to_sort)                                             # Sort and record every step
    steps = [{"bars": list(full), "compare": None, "range": None}]   
    merge_sort(to_sort, mode == "Packing", steps, full, 0)
    
    for n in range(len(to_sort)):                                    # Give each item its rank: #1 = first in the sorted order
        to_sort[n]["rank"] = n + 1

    if mode == "Packing":                                            # Build the result text (shown after the animation)
        text = "Load #1 into the car first (bottom/back), and the last item last (top).\n\n"
    else:
        text = "Take #1 out of the car first.\n\n"

    width = 0                                                        # Find the longest name, so every name gets padded to that width
    for n in range(len(to_sort)):
        if len(to_sort[n]["label"]) > width:
            width = len(to_sort[n]["label"])

    for n in range(len(to_sort)):                                    # Loop through each item in the sorted list and format its details into a string
        item = to_sort[n]
       
        if show_unit == item["unit"]:
            weight = item["weight"]                              
        else:
            weight_kg = lb_to_kg(item["weight"], item["unit"])
            if show_unit == "lb":
                weight = round(weight_kg / 0.453592, 2)
            else:
                weight = weight_kg

        weight_text = f"{weight:.2f} {show_unit}"
        text += (f"{n + 1:>2}. {item['label']:<{width}}  - {weight_text:>9},  "f"fragility {item['fragility']}\n")
        
    comparisons = 0    
    picture = ""
    for n in range(len(steps)):                                      # for each step in the sorting process, draw the current state of the bars and yield it to the front-end for display
        step = steps[n]
        if step["compare"] is not None:
            comparisons += 1
        finished = (n == len(steps) - 1)
        picture = draw_frame(step, n, len(steps), comparisons, finished)
        yield "Sorting...", gr.update(value=picture, visible=True)
        time.sleep(speed)

    yield text, gr.update(value=picture, visible=True)               # Then show the sorted list (keep the last picture on screen)

def draw_bars(step, finished):                                       # Draws a visual representation of the bars for the current step in the sorting process
    picture = "<div style='display:flex; justify-content:center; align-items:flex-end; gap:4px; height:300px'>"
    bars = step["bars"]
    total = len(bars)
    picture = "<div style='display:flex; align-items:flex-end; gap:4px; height:300px'>"

    for pos in range(total):                                         # Loop through each bar in the current step and determine its height and color based on its rank, whether it is being compared, and whether it is part of the section being merged
        item = bars[pos]
       
        height = 40 + 220 * (total - item["rank"] + 1) // total      # Height: rank #1 is the tallest bar

        if finished:
            colour = "#51cf66"                                     # green: all sorted
        elif step["compare"] is not None and (pos == step["compare"][0] or pos == step["compare"][1]):
            colour = "#ffd43b"                                     # yellow: being compared
        elif step["range"] is not None and step["range"][0] <= pos < step["range"][1]:
            colour = "#74c0fc"                                     # blue: section being merged
        else:
            colour = "#868e96"                                     # grey: waiting

        picture += ( 
            f"<div style='flex:1; max-width:60px; text-align:center; font-size:11px'>"
            f"<div>#{item['rank']}</div>"
            f"<div style='height:{height}px; background:{colour}; border-radius:4px 4px 0 0'></div>"
            f"<div style='overflow:hidden; white-space:nowrap'>{html.escape(item['label'])}</div>"
            f"</div>"
        )

    return picture + "</div>"


# ---------- The screen ----------
with gr.Blocks(theme=gr.themes.Glass(primary_hue="sky"), css="#item_list textarea #result_box textarea {font-family: monospace;}" "#score_note p {margin: 0;} #score_note {padding: 0;}" ".center {text-align: center;}") as demo:
    gr.Markdown("# Move-In Packing Priority", elem_classes="center")

    items = gr.State([])                                             # the list of items, kept between clicks

    with gr.Row():
        with gr.Column(scale=2):                                     # Left side (2/3): adding items
            name_box = gr.Textbox(label="Item name")
            weight_box = gr.Textbox(label="Weight")
            unit_box = gr.Radio(["kg", "lb"], value="kg", label="Unit")
            fragility_box = gr.Radio([1, 2, 3, 4, 5], value=3, label="Fragility (1 = sturdy, 5 = very fragile)")
            add_button = gr.Button("Add item")
            count_box = gr.Slider(1, max_items, value=8, step=1, label="How many random items")
            random_button = gr.Button("Generate random items")
            gr.Markdown("*Note: random items are made up for testing, so some may be unrealistic "
                        "(for example, a 45 kg lamp).*")

        with gr.Column(scale=1):                                     # Right side (1/3): displaying items and removing them
            item_list = gr.Textbox(label="Your items", lines=12, max_lines=12, interactive=False, elem_id="item_list")
            message = gr.Markdown()
            remove_box = gr.Textbox(label="Item number to remove")
            remove_button = gr.Button("Remove item")
            clear_button = gr.Button("Clear all")

    gr.Markdown("## Sort your items", elem_classes="center")   
    with gr.Row():                                                                                                 # Sorting options
        sort_by_box = gr.Radio(["Weight first", "Fragility first"], value="Weight first", label="Sort by")
        mode_box = gr.Radio(["Packing", "Unpacking"], value="Packing", label="Mode")
        show_unit_box = gr.Radio(["kg", "lb"], value="kg", label="Show weights in")

    speed_box = gr.Slider(0.2, 2, value=1, step=0.1, label="Seconds per step")                                     # Speed of the sorting animation
    sort_button = gr.Button("Sort with Merge Sort", variant="primary")                                             # Sort button
    gr.Markdown("*Note: Priority score is calculated from weight and fragility.*", elem_id="score_note") 
    picture = gr.HTML(visible=False) 
    result_box = gr.Textbox(label="Sorted order", lines=10, max_lines=10, interactive=False, elem_id="result_box") # result box for displaying the sorted order of items

# ---------- Button click events ----------
    add_button.click(
        add_item,
        inputs=[items, name_box, weight_box, unit_box, fragility_box],
        outputs=[items, message, item_list, name_box, weight_box],
    )

    remove_button.click(
        remove_item,
        inputs=[items, remove_box],
        outputs=[items, message, item_list, remove_box],
    )

    clear_button.click(
        clear_all,
        inputs=[],
        outputs=[items, message, item_list],
    )
    
    sort_button.click(
        sort_items,
        inputs=[items, sort_by_box, mode_box, show_unit_box, speed_box],
        outputs=[result_box, picture],
    )

    random_button.click(
        generate_random,
        inputs=[count_box],
        outputs=[items, message, item_list],
    )

demo.launch(
server_name="0.0.0.0",
server_port=int(os.environ.get("PORT", 7860))
)
