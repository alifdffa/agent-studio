# Requirements — Agent Studio

## Introduction
Agent Studio is a web app for a "what if" Shorts channel. A user enters a
scenario; six specialist agents produce a finished vertical video; a human
approves before anything is published. A gravity test Short built by the same
department already exists as proof the pipeline works.

## Glossary
- **Scenario**: a "What if …?" premise typed by the user.
- **Job**: one scenario's run through the six stages, with recorded outputs.
- **QA gate**: the automated + fresh-agent check that must pass before a job
  can be approved. **Publish gate**: the human Approve / Send back decision.

## Requirements

### Requirement 1 — Run a scenario end to end
**User Story:** As a creator, I want to type a scenario and get a finished
Short, so I can publish a video without doing the production work myself.

#### Acceptance Criteria
1. WHEN the user submits a scenario THEN the system SHALL create a job and
   run the six stages in order: Script, Visuals, Animation, Voice, Edit, QA.
2. WHEN a stage needs a hosted model and no key is configured THEN the system
   SHALL stop the job with a message naming the missing key, and SHALL NOT
   produce fake output for that stage.
3. WHEN all stages finish THEN the system SHALL show every stage's status
   and output on the job page.

### Requirement 2 — Video format
**User Story:** As a creator, I want every video to meet the channel spec,
so it is publishable without re-editing.

#### Acceptance Criteria
1. WHEN Edit finishes THEN the video SHALL be 1080x1920, H.264 + AAC,
   between 30 and 60 seconds long.
2. WHEN subtitles are rendered THEN they SHALL be narrator subtitles only,
   plain text with a black outline and no background box.
3. WHEN subtitles are rendered THEN there SHALL be no big beat text, no step
   pills, and no other on-screen text.

### Requirement 3 — QA gate
**User Story:** As a creator, I want bad videos caught before I see them,
so only good ones reach my approval.

#### Acceptance Criteria
1. WHEN Edit finishes THEN the system SHALL automatically run QA checks for
   resolution, duration, audio presence, and the subtitle rule.
2. WHEN any QA check fails THEN the job status SHALL be `qa_fail` and the
   job SHALL NOT be approvable.
3. WHEN QA passes THEN a fresh-agent verdict SHALL be recorded before the
   job reaches the human.

### Requirement 4 — Human publish gate
**User Story:** As a creator, I want the final say, so no agent can publish
without me.

#### Acceptance Criteria
1. WHEN a job is in `qa_pass` THEN the system SHALL offer Approve and
   Send back, and SHALL NOT offer either in any other status.
2. WHEN the user approves THEN the job SHALL be marked approved and the
   system SHALL NOT post, upload, or publish anything by itself.
3. WHEN the user sends a job back THEN its status SHALL be `sent_back` and
   the reason SHALL be recorded for the responsible stage.

### Requirement 5 — Style consistency
**User Story:** As a viewer, I want every video to feel like the same show,
so the channel is recognisable.

#### Acceptance Criteria
1. WHEN Visuals runs THEN the character SHALL be Bimo (boy in red beanie)
   only, consistent with previous videos.
2. WHEN Animation runs THEN movement SHALL be deliberately stiff and janky
   on purpose, matching the channel's comedic style. Pose snaps ARE the
   movement (they read as movement) — keep them. There SHALL be no screen
   shake.
3. WHEN Script runs THEN the script SHALL be in English, ~120 words, in
   3 beats, with every fact verified and the hook in the first 2 seconds.
