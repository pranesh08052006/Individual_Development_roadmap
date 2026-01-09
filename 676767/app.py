from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import json

app = Flask(__name__)
CORS(app)

# Load skill topics mapping
with open('skill_topics.json', 'r') as f:
    SKILL_TOPICS = json.load(f)

# Available skills for recommendation
AVAILABLE_SKILLS = list(SKILL_TOPICS.keys())


def get_skill_topics(skill):
    """Get weekly topics for a specific skill"""
    return SKILL_TOPICS.get(skill, [])


def calculate_topics_per_week(hours_per_day, experience_level):
    """Calculate how many topics can be covered per week based on user availability"""
    base_topics = 2
    
    # Adjust based on hours available
    if hours_per_day >= 4:
        base_topics = 3
    elif hours_per_day >= 2:
        base_topics = 2
    else:
        base_topics = 1
    
    # Adjust based on experience level
    if experience_level == "Beginner":
        return max(1, base_topics - 1)
    elif experience_level == "Intermediate":
        return base_topics
    else:  # Advanced
        return base_topics + 1


def merge_skill_topics(skills, topics_per_week):
    """Merge topics from multiple skills into a unified weekly timetable"""
    # Collect all topics with their skill labels
    all_topics = []
    for skill in skills:
        topics = get_skill_topics(skill)
        for topic in topics:
            all_topics.append({"skill": skill, "topic": topic})
    
    # Distribute topics across weeks
    weekly_timetable = []
    week_num = 1
    i = 0
    
    while i < len(all_topics):
        week_topics = []
        for _ in range(topics_per_week):
            if i < len(all_topics):
                week_topics.append(all_topics[i])
                i += 1
            else:
                break
        
        if week_topics:
            weekly_timetable.append({
                "week": week_num,
                "topics": week_topics
            })
            week_num += 1
    
    return weekly_timetable


def generate_week_explanations(weekly_timetable, total_weeks):
    """Generate explanations for each week"""
    explanations = []
    
    for week_data in weekly_timetable:
        week_num = week_data["week"]
        
        if week_num == 1:
            explanation = "Week 1 introduces foundational concepts to build your knowledge base."
        elif week_num == total_weeks:
            explanation = f"Week {week_num} completes your learning journey with final topics and integration."
        elif week_num <= total_weeks // 3:
            explanation = f"Week {week_num} focuses on building strong foundations required for advanced concepts later."
        elif week_num <= 2 * total_weeks // 3:
            explanation = f"Week {week_num} develops intermediate skills and practical applications."
        else:
            explanation = f"Week {week_num} covers advanced topics to solidify your expertise."
        
        explanations.append(explanation)
    
    return explanations


def generate_weekly_timetable(skills, hours_per_day, experience_level):
    """Generate complete week-by-week learning timetable"""
    # Calculate topics per week
    topics_per_week = calculate_topics_per_week(hours_per_day, experience_level)
    
    # Merge all skill topics into weekly schedule
    weekly_timetable = merge_skill_topics(skills, topics_per_week)
    
    # Calculate total weeks
    total_weeks = len(weekly_timetable)
    
    # Generate explanations for each week
    explanations = generate_week_explanations(weekly_timetable, total_weeks)
    
    # Add explanations to timetable
    for i, week_data in enumerate(weekly_timetable):
        week_data["explanation"] = explanations[i]
    
    return {
        "total_weeks": total_weeks,
        "topics_per_week": topics_per_week,
        "weekly_timetable": weekly_timetable
    }


def recommend_skills(current_role, target_role, experience_level):
    """Simple rule-based skill recommendation"""
    recommendations = []
    
    # Role-based recommendations
    role_skills = {
        "Software Developer": ["Python", "Data Structures", "Web Development"],
        "Data Scientist": ["Machine Learning", "Statistics", "Python"],
        "DevOps Engineer": ["DevOps", "Cloud Computing", "Database Management"],
        "Full Stack Developer": ["Web Development", "Database Management", "Python"],
        "ML Engineer": ["Machine Learning", "Python", "Statistics"],
        "Cloud Architect": ["Cloud Computing", "DevOps", "Database Management"]
    }
    
    # Get skills for target role
    target_skills = role_skills.get(target_role, ["Python", "Data Structures"])
    
    # Filter based on experience level
    if experience_level == "Beginner":
        recommendations = target_skills[:2]
    elif experience_level == "Intermediate":
        recommendations = target_skills[:3]
    else:
        recommendations = target_skills
    
    return recommendations


def calculate_dashboard_metrics(current_role, target_role, recommended_skills, known_skills, total_weeks, hours_per_day, experience_level):
    """Calculate dashboard metrics for skill gap analysis"""
    # Get all required skills for target role
    role_skills = {
        "Software Developer": ["Python", "Data Structures", "Web Development"],
        "Data Scientist": ["Machine Learning", "Statistics", "Python"],
        "DevOps Engineer": ["DevOps", "Cloud Computing", "Database Management"],
        "Full Stack Developer": ["Web Development", "Database Management", "Python"],
        "ML Engineer": ["Machine Learning", "Python", "Statistics"],
        "Cloud Architect": ["Cloud Computing", "DevOps", "Database Management"]
    }
    
    all_required_skills = role_skills.get(target_role, ["Python", "Data Structures"])
    total_required = len(all_required_skills)
    
    # Normalize known skills (trim, deduplicate)
    normalized_known = list(set([s.strip() for s in known_skills])) if known_skills else []
    
    # Calculate missing skills
    missing_skills = [s for s in recommended_skills if s not in normalized_known]
    
    # Build skill topics mapping for missing skills only
    missing_skills_with_topics = {}
    for skill in missing_skills:
        missing_skills_with_topics[skill] = get_skill_topics(skill)
    
    # Calculate known vs missing counts
    known_count = len(normalized_known)
    missing_count = len(missing_skills)
    
    # Calculate readiness percentage
    readiness = round((known_count / total_required * 100)) if total_required > 0 else 0
    
    # Difficulty breakdown (simple heuristic based on experience level)
    if experience_level == "Beginner":
        beginner_count = len(missing_skills)
        intermediate_count = 0
        advanced_count = 0
    elif experience_level == "Intermediate":
        beginner_count = max(0, len(missing_skills) - 2)
        intermediate_count = min(2, len(missing_skills))
        advanced_count = 0
    else:  # Advanced
        beginner_count = 0
        intermediate_count = max(0, len(missing_skills) - 1)
        advanced_count = min(1, len(missing_skills))
    
    return {
        "target_role": target_role,
        "total_required_skills": total_required,
        "known_skills": normalized_known,
        "known_skills_count": known_count,
        "missing_skills": missing_skills,
        "missing_skills_count": missing_count,
        "missing_skills_with_topics": missing_skills_with_topics,
        "total_learning_weeks": total_weeks,
        "daily_hours": hours_per_day,
        "readiness_percentage": readiness,
        "difficulty_breakdown": {
            "beginner_count": beginner_count,
            "intermediate_count": intermediate_count,
            "advanced_count": advanced_count
        }
    }


@app.route('/')
def index():
    """Serve the frontend"""
    return render_template('index.html')


@app.route('/api/skills', methods=['GET'])
def get_skills():
    """Get all available skills"""
    return jsonify({"skills": AVAILABLE_SKILLS})


@app.route('/api/recommend', methods=['POST'])
def recommend():
    """Generate personalized IDP with week-by-week timetable"""
    data = request.json
    
    # Extract user inputs
    current_role = data.get('current_role', '')
    target_role = data.get('target_role', '')
    experience_level = data.get('experience_level', 'Beginner')
    hours_per_day = int(data.get('hours_per_day', 2))
    selected_skills = data.get('selected_skills', [])
    
    # Handle current skills input (comma-separated string or list)
    known_skills_input = data.get('known_skills', [])
    if isinstance(known_skills_input, str):
        known_skills = [s.strip() for s in known_skills_input.split(',') if s.strip()]
    else:
        known_skills = known_skills_input
    
    # Recommend skills if none selected
    if not selected_skills:
        selected_skills = recommend_skills(current_role, target_role, experience_level)
    
    # Generate weekly timetable
    timetable_data = generate_weekly_timetable(selected_skills, hours_per_day, experience_level)
    
    # Calculate dashboard metrics
    dashboard_metrics = calculate_dashboard_metrics(
        current_role, 
        target_role, 
        selected_skills, 
        known_skills,
        timetable_data["total_weeks"],
        hours_per_day,
        experience_level
    )
    
    # Prepare response
    response = {
        "recommended_skills": selected_skills,
        "total_weeks": timetable_data["total_weeks"],
        "topics_per_week": timetable_data["topics_per_week"],
        "weekly_timetable": timetable_data["weekly_timetable"],
        "user_profile": {
            "current_role": current_role,
            "target_role": target_role,
            "experience_level": experience_level,
            "hours_per_day": hours_per_day
        },
        "dashboard": dashboard_metrics
    }
    
    return jsonify(response)


@app.route('/api/custom-plan', methods=['POST'])
def custom_plan():
    """Generate timetable for custom skill selection"""
    data = request.json
    
    skills = data.get('skills', [])
    hours_per_day = int(data.get('hours_per_day', 2))
    experience_level = data.get('experience_level', 'Beginner')
    
    if not skills:
        return jsonify({"error": "No skills selected"}), 400
    
    # Generate weekly timetable
    timetable_data = generate_weekly_timetable(skills, hours_per_day, experience_level)
    
    response = {
        "selected_skills": skills,
        "total_weeks": timetable_data["total_weeks"],
        "topics_per_week": timetable_data["topics_per_week"],
        "weekly_timetable": timetable_data["weekly_timetable"]
    }
    
    return jsonify(response)


if __name__ == '__main__':
    app.run(debug=True, port=5000)
