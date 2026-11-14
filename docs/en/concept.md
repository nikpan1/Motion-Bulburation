# Motion-Bulbulation concept

[Polski](../pl/concept.md)

Motion-Bulbulation analyzes how a person performs an exercise and gives them specific adjustments to try. It compares the movement with a reference recording and uses a biomechanical model to interpret point trajectories as joint and segment motion. In S3, that interpretation supports generating corrections, explaining their modeled effects and checking joint constraints. [S3 results](development/s3-results.md)

## What the user provides

- A video of their own performance showing at least one complete repetition.
- A video showing the intended execution of the same exercise, such as a demonstration from an instructor.

Both recordings should show the body parts involved throughout the repetition. The two people may move at different speeds and have different body proportions.

## What the system does

1. Checks whether both recordings show enough of the movement to compare them.
2. Estimates how the body moves in each recording and compares corresponding phases of the exercise, such as the descent and ascent of a squat.
3. Interprets the motion through supported biomechanical parameters and compares them at temporally matched moments, accounting for differences in body proportions.
4. Uses the model's parameters and relationships to propose changes relative to the intended execution and evaluate their predicted effects.
5. Checks proposed adjustments against model constraints and prioritizes those the available evidence best supports; reference differences alone do not establish exercise errors.

## What the user receives

The system returns a short list of prioritized suggestions. Each identifies the phase and body part involved, describes what the system observed, and explains what to adjust and why. A visual comparison highlights the relevant moment and body part in the two recordings.

For example, if a squat variation calls for a specific depth and the person starts rising too early, the system could mark that moment and suggest descending slightly farther before rising, provided the adjustment fits the model's joint movement limits.

If the comparison supports no adjustment, the system reports that outcome. If a recording provides too little evidence for a reliable comparison, the system identifies what was missing and suggests how to record it again.

## Coach and exercise participant scenario

A coach could upload reference recordings and assign exercises to individual participants. Participants could record their own performance and get feedback between coaching sessions. If a clear issue recurs across recordings, the platform could notify the coach so they can review it.

See the [research problem](problem.md) for the proposed study and the [development process](development/README.md) for the planned work.

[Possible extensions beyond the MVP](future-extensions.md) record two later directions: coach instructions accompanying the reference video and generated stick-figure animations of corrections.
