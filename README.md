# choreify
Lets make doing chores fun for children

## Backend (in progress)
See `backend/README.md` for the FastAPI backend setup and endpoints.

## Product plan: Household Chore Gamification App

### 1) Vision and goals
- Make chores fun and transparent with a game-like token system.
- Give parents control over tasks, deadlines, and verification.
- Give kids clear expectations, rewards, and quick feedback.
- Keep verification safe, fair, and overrideable by parents.

### 2) Core roles and permissions
**Family environment**
- A single shared "Household" where all members live.
- Parents are Admins; kids are Players.

**Parent role (Admin)**
- Create and manage household.
- Invite members.
- Create and assign chores with rewards and deadlines.
- Configure verification rules and AI checks.
- Approve, reject, or override AI results.
- Manage shop items and pricing.
- View progress and analytics.

**Kid role (Player)**
- View assigned and available chores.
- Accept chores if allowed by parent.
- Complete chores by submitting proof photo(s).
- Earn tokens/gems and spend them in the shop.
- View progress and achievements.

### 3) Game mechanics
- **Tokens/Gems** are earned for completed chores.
- **Shop** is parent-managed; items can be physical or privileges.
- **Levels/Badges (optional)** for streaks, reliability, or difficulty.
- **Daily/weekly goals** for motivation and consistency.

### 4) Chore model (detailed)
Each chore includes:
- Title, description, and optional checklists.
- Assigned kid(s) or open-to-claim.
- Reward (tokens/gems).
- Deadline and due time.
- Difficulty or effort rating.
- Required proof: photo (1+), optional short note.
- Criteria hints for AI (e.g., "sink empty, counters clear").
- Repeat rules (daily/weekly/custom).
- Grace period, late penalty (optional).

### 5) AI verification pipeline (with failsafe)
**Primary flow**
1. Kid submits photo(s) + optional note.
2. AI model checks:
   - Task type recognition (e.g., "clean room").
   - Visual completion criteria (e.g., "no visible trash").
   - Confidence score and explanation.
3. Decision:
   - Auto-approve if high confidence.
   - Auto-reject if clear failure.
   - Flag for parent review if uncertain.

**Failsafe / override**
- Parent always sees the photo and AI notes.
- Parent can approve or reject with one tap.
- Parent can set "Always manual approval" for specific chores.
- If AI fails or is unavailable, default to parent review.

### 6) Task flow (parent and kid)
**Parent**
- Create chore -> set rewards, deadline, criteria, and proof rules.
- Assign to kid(s) or allow claiming.
- Monitor status (new, in progress, submitted, approved, rejected).

**Kid**
- See assigned chores.
- Complete chore and submit photo.
- Receive instant feedback (AI) or waiting status.
- Earn tokens on approval.

### 7) Shop system
**Parent managed items**
- Name, description, price (tokens/gems).
- Stock or limited quantity.
- Redemption rules (time window or approval).

**Kid experience**
- Browse shop, buy item, and request redemption.
- Parent can confirm redemption (optional).

### 8) Deadlines and criteria
- Deadlines must be clear (date + time).
- Parent can add:
  - "Must be done before dinner" or "before 7 PM".
  - Late penalties or reduced rewards.
  - Minimum photo quality rules (lighting, angle).
- Escalation: reminders to kid and parent.

### 9) Notifications and reminders
- Push or email reminders for upcoming deadlines.
- Submission received and status updates.
- Shop purchase and redemption alerts.

### 10) Subscription and access (2-week free trial)
- 14-day free trial starts when a household is created.
- After trial, subscription is required for full access.
- Subscription price: $17/month.
- Parents manage billing; kids remain in the household.
- If expired, chores and shop become read-only until renewal.

### 11) Data model (high level)
- Household: id, name, timezone
- User: id, role, household_id
- Chore: id, title, description, reward, deadline, criteria
- Assignment: chore_id, kid_id, status, timestamps
- Submission: photos, note, ai_result, confidence
- Token ledger: user_id, delta, reason
- Shop item: id, price, stock, redemption_rules
- Purchase: item_id, user_id, status
- Subscription: household_id, status, trial_end, plan

### 12) Security and privacy
- Parental control and approval required for account creation.
- Photos stored securely; only household members can view.
- Automatic deletion policies or parent-managed retention.
- Transparent AI decisions and logs for accountability.

### 13) MVP scope
**Must have**
- Household creation and role assignment.
- Chore creation, assignment, deadlines.
- Photo submission and AI verification (basic).
- Parent override and manual review.
- Token earning and shop purchase.

**Nice to have**
- Streaks, badges, and levels.
- Multi-photo submissions and before/after comparison.
- Advanced analytics and weekly reports.

### 14) Future enhancements
- AR guides for chore steps.
- Adaptive rewards based on performance.
- Cross-household leaderboards (optional).
- Integration with smart home devices.

## Product plan: household chore gamification app

### Goal
Create a family-friendly app that makes housekeeping chores fun and measurable.
Parents create a home environment, assign roles, delegate chores with token
rewards, and verify completion (AI + manual override). Kids earn tokens and
spend them in a parent-curated shop.

### Core user roles
- Parent: creates the home environment, configures rules, assigns chores,
  validates completion, and manages the shop.
- Child: views assigned chores, completes chores, submits proof photo,
  earns tokens/gems, and spends tokens in the shop.

### Environments (family spaces)
- A family can create one or more "home environments".
- Each environment has:
  - Name, optional avatar/icon, timezone, and household rules.
  - Members list with role assignments (parents vs kids).
  - Optional rooms/areas (kitchen, bathroom, bedroom) for task tagging.

### Roles and permissions
- Parent:
  - Can invite members, assign roles, create chores, approve/deny completion.
  - Can configure deadlines, recurrence, and acceptance criteria.
  - Can manage tokens/gems and shop inventory.
- Child:
  - Can view assigned chores and submit completion with photos.
  - Can track earned tokens and redeem them in the shop.
  - Cannot modify other members or chore definitions.

### Chore creation and delegation
Parents create chores with the following fields:
- Title and description.
- Assigned child (or group of children).
- Token/gem reward value.
- Deadline and time window (due date, time of day).
- Optional recurrence (daily, weekly, custom schedule).
- Optional criteria: room/area, required supplies, "before and after" photos.
- Optional difficulty/priority.
- Optional "must be done by" and "earliest start" windows.

### AI-based chore verification
When a child completes a task:
1. The child marks the chore as done and uploads a photo (or photo pair).
2. The AI model receives:
   - Chore title and description.
   - Any criteria or room tags.
   - Photo evidence.
3. The AI returns a structured result:
   - Pass/Fail/Needs Review.
   - Confidence score.
   - Short explanation (for transparency).

### Parent override (failsafe)
Parents must be able to override AI decisions:
- If AI says "Fail" or "Needs Review", parent can manually approve.
- If AI says "Pass", parent can still reject on review.
- Parent review view shows:
  - Submitted photo(s).
  - Chore details and criteria.
  - AI decision and explanation.
- Override actions:
  - Approve completion and grant tokens.
  - Reject and request re-do (optional note to child).

### Deadlines and rules
Parents can define rules per chore:
- Hard deadline (after which chore is late).
- Grace period with reduced rewards.
- Late policy (no reward, partial reward, or parent review required).
- Reminder schedule (push notifications or emails).

### Tokens/Gems
- Tokens are earned per completed chore.
- Parents can adjust token values or issue bonus tokens.
- Optional caps per day/week (to avoid grinding).
- Token ledger with history:
  - Earned (chore completion).
  - Spent (shop redemptions).
  - Adjustments (parent bonus or correction).

### Shop and rewards
Parents create a shop of items for token redemption:
- Item name, description, image (optional).
- Token cost.
- Quantity (optional inventory limit).
- Redemption rules (cooldowns, once per week).
- Delivery method (e.g., "extra screen time", "ice cream", "toy purchase").

### Key user flows
1. Parent onboarding:
   - Create environment -> invite family -> assign roles.
2. Chore setup:
   - Create chores -> assign to kids -> set tokens/deadlines.
3. Child completion:
   - View chore list -> complete -> upload photo -> submit.
4. AI + review:
   - AI evaluates -> pass/fail -> parent override if needed.
5. Rewards:
   - Tokens credited -> child redeems in shop -> parent fulfills.

### Subscription and trial
- 14-day free trial per household on first signup.
- Subscription price: $17/month.
- After trial, subscription required to create/assign chores and manage shop.
- If subscription lapses, household data remains but actions are read-only.

### Data model (high level)
- User: id, name, role, environment_id.
- Environment: id, name, timezone, members.
- Chore: id, title, description, assigned_to, reward, criteria, deadline.
- Submission: id, chore_id, photos, ai_result, status, reviewer.
- TokenLedger: id, user_id, amount, reason, timestamp.
- ShopItem: id, name, cost, availability, rules.
- Redemption: id, item_id, user_id, status, timestamp.
- Subscription: id, environment_id, status, trial_end, plan.

### Non-functional requirements
- Privacy: store and protect child photos securely.
- Safety: parental consent and role verification.
- Reliability: fallback to manual review when AI is unavailable.
- Auditing: keep a decision log for AI and parent overrides.
- Accessibility: kid-friendly UI, large buttons, simple language.

### MVP scope
- Single environment per family.
- Manual chores creation and assignment.
- Photo submission with AI check and parent override.
- Tokens and simple shop with redemption history.
- Basic notifications.

### Future enhancements
- Multi-room checklists (multi-step chores).
- Streaks, badges, and achievements.
- Family leaderboards and weekly goals.
- Voice assistant integration (reminders).
- Advanced AI models with before/after comparisons.
