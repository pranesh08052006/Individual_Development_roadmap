# Intelligent Recommendation System for Personalized IDPs

## Features
✅ Week-by-week learning timetable generation
✅ Skill-to-topics mapping with 8 skills
✅ Multi-skill merging logic
✅ Time-based adjustment (hours per day)
✅ Experience-level adaptation (Beginner/Intermediate/Advanced)
✅ Week-level explanations
✅ Guaranteed completion by final week

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python app.py
```

3. Open browser:
```
http://localhost:5000
```

## API Endpoints

### GET /api/skills
Returns all available skills

### POST /api/recommend
Generate personalized IDP with weekly timetable

Request body:
```json
{
  "current_role": "Junior Developer",
  "target_role": "Data Scientist",
  "experience_level": "Beginner",
  "hours_per_day": 2
}
```

Response:
```json
{
  "recommended_skills": ["Machine Learning", "Statistics"],
  "total_weeks": 4,
  "topics_per_week": 2,
  "weekly_timetable": [
    {
      "week": 1,
      "topics": [
        {"skill": "Machine Learning", "topic": "Introduction to ML, Types of ML"},
        {"skill": "Statistics", "topic": "Mean, Median, Mode"}
      ],
      "explanation": "Week 1 introduces foundational concepts..."
    }
  ]
}
```

### POST /api/custom-plan
Generate timetable for custom skill selection

Request body:
```json
{
  "skills": ["Python", "Web Development"],
  "hours_per_day": 3,
  "experience_level": "Intermediate"
}
```

## Backend Logic

### Key Functions

1. **get_skill_topics(skill)** - Retrieves weekly topics for a skill
2. **calculate_topics_per_week(hours, level)** - Determines topics per week based on availability
3. **merge_skill_topics(skills, topics_per_week)** - Combines multiple skills into unified timetable
4. **generate_week_explanations(timetable, total_weeks)** - Creates contextual explanations
5. **generate_weekly_timetable(skills, hours, level)** - Main orchestrator function

### Time-Based Adjustment
- 1-2 hours/day: 1 topic/week (Beginner), 2 topics/week (Intermediate+)
- 2-4 hours/day: 1 topic/week (Beginner), 2 topics/week (Intermediate+)
- 4+ hours/day: 2 topics/week (Beginner), 3 topics/week (Intermediate+)

### Skill Coverage
All 8 skills mapped with 4-6 weekly topics each:
- Machine Learning (4 topics)
- Statistics (4 topics)
- Python (5 topics)
- Data Structures (5 topics)
- Web Development (6 topics)
- Cloud Computing (4 topics)
- DevOps (5 topics)
- Database Management (5 topics)

## Project Structure
```
676767/
├── app.py                 # Main Flask backend
├── skill_topics.json      # Skill-to-topics mapping
├── requirements.txt       # Dependencies
├── templates/
│   └── index.html        # Frontend UI
└── README.md             # Documentation
```
