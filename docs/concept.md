# Motion-Bulbulation concept

Motion-Bulbulation analyzes how a person performs an exercise and gives them specific adjustments to try. It uses a reference recording of the same exercise to guide the comparison and a biomechanical model to check proposed adjustments against joint movement limits.

## What the user provides

- A video of their own performance showing at least one complete repetition.
- A video showing the intended execution of the same exercise, such as a demonstration from an instructor.

Both recordings should show the body parts involved throughout the repetition. The two people may move at different speeds and have different body proportions.

## What the system does

1. Checks whether both recordings show enough of the movement to compare them.
2. Estimates how the body moves in each recording and compares corresponding phases of the exercise, such as the descent and ascent of a squat.
3. Identifies differences that may warrant an adjustment, accounting for differences in pace and body proportions. A difference warrants a suggestion when it matters to the intended execution of the exercise.
4. Checks proposed adjustments against the joint movement limits in the biomechanical model and prioritizes those the available evidence best supports.

## What the user receives

The system returns a short list of prioritized suggestions. Each identifies the phase and body part involved, describes what the system observed, and explains what to adjust and why. A visual comparison highlights the relevant moment and body part in the two recordings.

For example, if a squat variation calls for a specific depth and the person starts rising too early, the system could mark that moment and suggest descending slightly farther before rising, provided the adjustment fits the model's joint movement limits.

If the comparison supports no adjustment, the system reports that outcome. If a recording provides too little evidence for a reliable comparison, the system identifies what was missing and suggests how to record it again.

See the development process for the proposed stages and completion criteria ([English](development/README.md), [Polski](development/README.pl.md)).
