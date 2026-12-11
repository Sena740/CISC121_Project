# CISC121_Project

## Chosen Problem
Problem #4 (Move-In Packing Priority) was chosen for this project, which sorts a list of items by their given priority score to make sure the order of packing/unpacking makes sense.
For the priority score, each item gets one score from its weight and fragility, where the chosen factor (weight or fragility) decides the order and the other only breaks ties.

## Chosen Algorithm (name + why it fits)
Merge sort was chosen for this problem set due to multiple reasons. The biggest one was that it is stable, and with a potential for items to have the same priority score, a stable sort helps keep their original order. Furthermore, merge sort always runs on O(n log n) while quick sort has a worst case of O(n²), leading to a choice of favouring merge over quick sort.

### Preconditions
Merge sort does not need the data to be pre-sorted, but the input must be valid. The app checks this before sorting:

| Precondition | How the app enforces it |
|---|---|
| Every item has a name | Empty names are rejected with an error message |
| Weight must be greater than 0 and at most 100 kg / 220 lb | Non-numbers and out-of-range values are rejected with an error message |
| Weight has at most 2 decimals | Automatically rounded if decimals exceed 2 |
| All weights are in the same unit | Converted to kg (rounded to 2 decimals) before scoring |
| Fragility is a whole number from 1 to 5 | Entered with a slider, so invalid values are impossible |
| The list has 1–20 items | "Add item" is blocked at 20, "Sort" is blocked when the list is empty |

### What the user will see
- A section to create a list of items for it to be sorted
- A random item generator for faster and easier creation of list of items
- Visualization of the merge sort using bars and animation
  - **Bar height** = priority (the tallest bar is #1, the top priority)
  - **#number above each bar** = its final position in the sorted order
  - **Grey** = waiting, **Blue** = the section currently being merged,
    **Yellow** = the two items being compared, **Green** = fully sorted
  - A step counter and a comparison counter above the bars
- A list of sorted items at the end as a result

## Problem Breakdown & Computational Thinking
### Decomposition
1. User adds items (name, weight + unit, fragility) or generates random items
2. Validate each item and show an error message if something is wrong
3. Convert all weights to kg (rounded to 2 decimals)
4. Calculate each item's priority score based on the chosen mode (weight-first or fragility-first)
5. Merge sort the items by score:
   - Split the list in half, again and again, until each part has 1 item
   - Merge the parts back together in sorted order
6. Flip the order if Unpacking mode is chosen
7. Show the final packing/unpacking list to the user

### Pattern Recognition
- The same **split** step repeats on every half until each piece has 1 item
- The same **merge** step repeats at every level: compare the first item of each half, take the one with the higher score, and repeat until one half is empty, then add the leftovers
- A list of n items goes through about log₂(n) levels of splitting and merging

### Abstraction
**Shown to the user:**
- Which parts are being split and merged
- Which two items are being compared at each step
- The final ordered list and each item's score

**Hidden from the user:**
- The kg/lb conversion maths
- The recursion and how the computer keeps track of it
- Priority score

### Algorithm Design (Input → Processing → Output)
- **Input (GUI):** text box for name, number box for weight, kg/lb dropdown, fragility buttons (1–5), "Add item", "Remove", "Clear all", random generator (1–20 items), sort mode, packing/unpacking choice
- **Processing:** validate → convert to kg → calculate score → merge sort → flip if unpacking
- **Output (GUI):** step-by-step simulation, then the final ordered list

**Data structure:** a Python list of dictionaries, one per item:
`{"label": str, "weight": float, "unit": str, "fragility": int, "score": float}`

### Flowchart
```mermaid
flowchart TD
    A[Start] --> B[Add items or generate random items]
    B --> C{Is the input valid?}
    C -- No --> D[Show error message]
    D --> B
    C -- Yes --> E[Add item to the list]
    E --> F[User chooses sort options and presses Sort]
    F --> G[Convert weights to kg and calculate priority scores]
    G --> H{Packing or Unpacking?}
    H -- Packing --> I[Merge sort: highest score first]
    H -- Unpacking --> J[Merge sort: lowest score first]
    I --> K[Play the bar animation]
    J --> K
    K --> L[Show the sorted list]
    L --> M[End]
```
## Steps to Run (local) + requirements.txt 
1. Download the project or clone the repository
2. Install the required package (requirements.txt)
   ```
   pip install -r requirements.txt
   ```
4. Run the app.py
5. Open the link shown in the terminal (usually **http://localhost:7860**)
6. To stop the app, press **Ctrl + C** in the terminal
   
## Render Link
https://cisc121-project-mlbr.onrender.com/

## Demo video/gif/screenshot of test
https://github.com/user-attachments/assets/e9307bb3-dbc9-4142-afad-9e6cdd36fce3

<sub>*Note: This video was compressed to fit GitHub's 10 MB upload limit, so it may look slightly less sharp than the actual app.*</sub>

## Testing (what you tried + edge cases) 
### What I tried
- Typing in sets of items with different varaities
- Generating different amounts of random items to test multiple results
- Tested the merge sort based on different priority settings and sorting speed

**Example:** Books 15 kg (fragility 1), TV 15 kg (5), Lamp 3 kg (5), Pillow 1 kg (1)
- Expected (Weight first, Packing): Books, TV, Lamp, Pillow
- Actual: Books, TV, Lamp, Pillow

<sub>*See the demo video for what I tested*</sub>

### Edge cases
The following actions would result in an error message:
- Invalid inputs such as no label or weight value, strings for weights, or input of 0 or negative integer for weight
- Surpassing the weight limit of 100kg/220lb
- Trying to add more items after the limit (20 items max)
- Removing an item from an empty list
- Removing an item by an invalid input (str or invalid number)
- Sorting with an empty list

The following actions would result in a fix:
- Using more than 2 decimals for the weight value (will automatically round to the nearest second decimal point)
- Items entered in kg and lb are converted to kg before scoring, so they compare fairly

https://github.com/user-attachments/assets/51d80517-4a4d-4b90-ad00-60ca7b4d3442

<sub>*Note: This video was compressed to fit GitHub's 10 MB upload limit, so it may look slightly less sharp than the actual app.*</sub>
## Author & AI Acknowledgment (sources + AI use, if any) 
**Author:** Sena Nishimura, CISC 121 (Fall 2026)
### Sources
- Merge sort base structure adapted from the CISC 121 course sample code
- [Gradio documentation](https://www.gradio.app/docs) for the interface components
- [Sorting Algorithm Visualizer](https://sorting.gru0.dev/) inspiration for the bar-style animation
### AI Use
- I used Claude (Anthropic) as a tutor and coding assistant for this project.
- Anthropic. (2026). *Claude* (Opus 5.5) [Large language model]. https://claude.ai 
