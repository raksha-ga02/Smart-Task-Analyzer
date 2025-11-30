Smart Task Analyzer — README

This project is a small end-to-end task-prioritization system built using Django (backend) and HTML/CSS/JS (frontend).
It analyzes tasks, computes priority scores, detects dependency issues, and visually displays results using graphs and a matrix layout.
I tried to build the project in a clean, structured way so each file has a clear purpose.

**A. Project Overview**

The goal of this assignment was to design a task-priority algorithm that feels realistic and helpful.
The system considers urgency, importance, effort, dependencies, holidays, overdue dates, and even learns from user feedback.
It also includes a responsive frontend that communicates with the Django backend.

Features Included:

- Priority scoring algorithm

- Circular dependency detection

- Date intelligence (holidays, weekends, overdue boost)

- Learning system that adjusts weights

- Eisenhower Matrix classification

- Dependency graph visualization

- Unit tests for core logic

- Clean UI with dark mode & theme options

**B. Installation & Setup:** 

1. Install Python 3.9+
- Check with: python --version

2. Create a Virtual Environment
- python -m venv venv

4. Activate the Virtual Environment
- venv\Scripts\activate

5. Install All Dependencies
- pip install -r requirements.txt


6. Apply Migrations
- python manage.py migrate

7. Run the Django Backend Server
- python manage.py runserver
- Backend API runs at: http://127.0.0.1:8000/

8. Open the Frontend

- Open index.html directly in your browser

9. Run Unit Tests 
- python manage.py test

**C. Algorithm Overview:**

1. Urgency (Most Important Factor)

- If a task is overdue → extra boost

- If due soon → higher urgency

- If due on a weekend or Indian holiday → slightly lower urgency

2. Importance (User Rating 1–10)

- Higher importance directly increases the score

- Helps balance long-term important tasks vs urgent tasks

3. Effort (Quick Wins Logic)

- Lower hours = higher score

- Encourages doing quick tasks when stuck

4. Dependencies

- Tasks that block other tasks get a small score boost

5. Strategies

- The user can choose different strategies:

- Fastest Wins → focuses on quick tasks

- High Impact → importance matters most

- Deadline Driven → urgency dominates

- Smart Balance → mixes all 4 factors

6. Learning System

- If user clicks “Helpful”, algorithm slightly increases weights

- If “Not Helpful”, weights decrease

- System gradually adapts based on how the user works

7.  Dependency Graph Visualization

- Show tasks in order using a simple ASCII arrow format.

8. Date Intelligence

- Uses the holidays library so holiday dates automatically work for every year.

9. Eisenhower Matrix
- Classify tasks into 4 quadrants:
Do First, Schedule,Delegate, Don’t Do

- Uses urgency & importance & score thresholds.

10. Dark Mode & Theme Switcher

- Frontend supports multiple color themes and persistent dark mode.


**D. Algorithm Explanation** 

The goal of this project was to create a scoring system that behaves more realistically than simply sorting tasks by due date. In real life, people consider multiple factors together—urgency, importance, how long something will take, and whether a task blocks others. So the algorithm tries to bring these ideas together in a structured way.

The first part of the scoring logic focuses on urgency. The system calculates how many days are left before a task’s due date. If a task is overdue, it receives an automatic boost because overdue items usually become top priority. For upcoming tasks, the urgency score decreases as the due date gets farther away. I also added weekend and holiday awareness: if a task is due on a Saturday, Sunday, or an Indian public holiday (using the holidays library), the urgency score gets reduced slightly. This is because we normally don’t treat these days as active working days.

Next is importance, which is a simple 1–10 scale. Higher importance pushes the score up and is weighted differently depending on the chosen strategy. For example, in the “High Impact” strategy, importance gets much more weight than other factors.

Effort is handled in the opposite way—lower effort increases the score. This helps highlight “quick wins”. A smaller task often becomes a good candidate for getting done early, even if it’s not extremely urgent.

Dependencies are also included in the scoring. If a task has dependencies, it means other tasks are waiting for it, so I give it a higher priority by modifying the dependency score accordingly. The project also checks for invalid or circular dependencies to prevent confusing results.

Finally, there is a learning system that adjusts the weights dynamically. When a user marks whether a recommended task was helpful or not, the algorithm slightly changes its weighting over time. This makes the system adaptive instead of static.

Overall, the idea was to make a scoring system that feels closer to how people actually think when choosing what to do next.

**E. File Explanations:**
1. index.html — Main User Interface

- This file contains the complete layout of the webpage, including the task form, strategy selector, results section, Eisenhower Matrix, dependency graph, and bulk input area.

- All frontend components (buttons, inputs, grid layout) are structured here, and JavaScript hooks connect these elements to functionality.

- It includes the mobile menu, dark mode button, and theme selector so that the UI works smoothly across screen sizes.

- The HTML sections also define placeholders (#results, #q1_tasks, etc.) where the backend analysis results, dependency graph, and Eisenhower Matrix get displayed.

2. script.js — Frontend Logic & All Interactions

- This file handles all user actions: adding tasks, validating inputs, sending API requests, and displaying responses.

- It renders the Priority Cards, ASCII Dependency Graph, and the full Eisenhower Matrix View based on backend data.

- Implements optional features like Dark Mode, Theme Switcher, Scroll Animations, and the Mobile Slide-In Menu, making the UI interactive.

- Contains the Learning System frontend logic: when the user clicks “Helpful/Not Helpful”, a POST request is sent to update algorithm weights.

3. styles.css — Theme, Layout, and Visual Design

- Defines all UI styles including spacing, colors, animations, gradients, card designs, responsive behaviors, and dark mode adjustments.

- Includes multiple color themes (default, ocean, sunset, forest), which can be switched by the user from the navbar.

- Styles the Eisenhower Matrix, Result Cards, Dependency Graph, and feedback buttons to look clean and professional.

- Implements responsive design rules so the UI works on mobile, tablet, and laptops without breaking elements.

4. models.py — Database Structure 

- Defines the Task model, which represents every task with fields for title, due date, importance, estimated hours, and dependency list.

- Store tasks in a clean, normalized format so they can be validated, analyzed, and ranked by the scoring algorithm.

- Includes an AlgorithmWeights model which stores 4 adjustable weights (urgency, importance, effort, dependencies).

- These weights are updated by the Learning System when the user gives feedback so the algorithm becomes personalized over time.

5. serializers.py — Validation & Controlled Data Input

- Ensures that incoming task data from the frontend is valid before it reaches scoring logic.

- Automatically checks field types (date, integer, float, list), so the backend never receives malformed data.

- Acts as a security layer ensuring controlled input into the scoring algorithm.

- Makes the API more reliable by rejecting invalid tasks early.

6. scoring.py — Core Priority Algorithm 

- Contains the complete priority scoring logic where urgency, effort, importance, and dependencies are converted into a numeric score.

- Implements Date Intelligence using the holidays library, which automatically detects Indian public holidays without hardcoding them.

- Has logic to detect circular dependencies and invalid dependencies to avoid infinite loops.

- Supports all 4 strategies (Smart Balance, Fastest Wins, High Impact, Deadline-Driven) and applies the Learning System weights for Smart Balance mode.

7. views.py — All API Endpoints & Backend Flow

- Processes incoming API requests (/analyze, /suggest, /feedback) and sends back JSON responses to the frontend.

- The /analyze/ API validates task data, detects cycles, scores tasks, sorts them, and returns full explanations.

- The /suggest/ API returns the top 3 recommended tasks for the day.

- The /feedback/ API updates algorithm weights depending on user feedback, which powers the Learning System to improve future rankings.

8. tests.py — Unit Tests for Algorithm Reliability

- Contains multiple unit tests to ensure the scoring logic always returns positive, meaningful scores.

- Tests dependency impact and validates that tasks with dependencies are correctly prioritized.

- Includes a test for circular dependency detection to make sure the system does not enter an infinite loop.

- These tests prove the correctness and stability of the algorithm, which is a required part of the evaluation.

9. Dependency Graph Visualization 

- The ASCII graph visually represents dependencies from top to bottom in a simple arrow format.

- Makes it easier for the user to understand how tasks are connected.

- The backend ensures there are no missing or circular dependencies before creating the graph.

- This feature demonstrates structural understanding of workflows and adds clarity to task planning.

10. Date Intelligence 

- Uses the holidays library to automatically detect Indian public holidays.
- Reduces urgency for tasks due on weekends or holidays since people generally don’t work then.

- Gives large priority boosts to overdue tasks so missed deadlines rise to the top.

- Makes the scoring algorithm more realistic and calendar-aware.

11. Eisenhower Matrix View 

- Classify tasks into 4 quadrants using urgency score + importance/priority score.

- Uses dynamic thresholds (based on distribution of scores) instead of rigid rules.

- Helps users visually understand which tasks need immediate attention.

- Enhances the UI by adding a strategic planning perspective beyond just scores.

12. Learning System 

- When the user clicks “Helpful/Not Helpful”, the backend adjusts priority weights.

- Gradually increases or decreases urgency and importance influence.

- Normalizes all weights, so they always add up to 1.

- Makes the algorithm adapt to each user’s real habits and preferences.

13. Unit Tests Logic 

- Confirms that score calculation works as expected.

- Checks that tasks with dependencies get logically higher scores.

- Validates circular dependency detection to maintain system stability.

- Makes the backend trustworthy and safe for all future updates.

**F. API Endpoints**

1.POST /api/tasks/analyze/

- Input:
{"tasks": [ ... ]}

- Output:
Sorted tasks with scores & explanations.

2. GET /api/tasks/suggest/
- Returns top 3 tasks based on current strategy.

3. POST /api/tasks/feedback/

- Used by learning system to shift algorithm weights.

**G. Commit History**
- Initial Django project setup with REST framework
- Added Task and AlgorithmWeights models
- Implemented scoring algorithm with urgency, importance, effort, dependency logic
- Added circular dependency detection and validation
- Integrated python-holidays for automatic holiday detection
- Added analyze, suggest, and feedback API endpoints
- Added learning system to adjust weights from feedback
- Added unit tests for scoring and cycle detection
- Built frontend UI with forms, results, and priority indicators
- Added Eisenhower Matrix and dependency graph view
- Improved responsive UI, dark mode, and theme switcher
- Refactored scoring and views for cleaner logic
- Added README and final documentation
- Final cleanup before submission

H. Bonus Challenges Attempted:

1. Dependency Graph Visualization

- Using ASCII arrows to show ordering and flow.

2. Date Intelligence

- Weekend and holiday logic using the holidays package.

3. Eisenhower Matrix View

- Dynamic thresholding using urgency and importance + score percentile.

4. Learning System

- Weights adjust based on real-time feedback.

5. Unit Tests

Tests written for:

- Scoring logic

- Dependency impact

- Circular dependency detection


**I. Conclusion:**

This project is a Smart Task Analyzer that helps decide which tasks should be done first by scoring them based on urgency, importance, effort, and dependencies. I built both the backend and the frontend so the system can take a list of tasks, calculate priority, and show clear explanations, a visual dependency graph, and an Eisenhower Matrix. The backend includes holiday-aware date logic, cycle detection, and a small learning system that adjusts weights based on user feedback. Overall, the goal was to create a clean, simple tool that organizes tasks intelligently and gives a smooth, responsive user experience.

**J. Future Improvements:**

- Add a proper graph visualization using D3.js or mermaid.js

- Store tasks permanently in the backend 

- Provide user accounts and personalized algorithm tuning

- Add drag-and-drop task ordering for UI convenience

- Create a dashboard page for analytics and history of changes

- Implement caching for faster repeated analysis

**K. Time Breakdown** 

- Backend Models & Basic Setup	   ~20 min
- Core Scoring Algorithm	  ~45 min
- Dependency Handling & Edge Cases	~20 min
- Learning System (weights tuning)	~15 min
- API Endpoints (analyze, suggest, feedback)	~30 min
- Frontend UI & Result Cards	~30 min
- Eisenhower Matrix & Dependency Graph	~20 min
- Styling & Light Animations	~15 min
- Testing & Debug Fixes	~10 min
- README Writing	~10 min

