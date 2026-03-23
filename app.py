from flask import Flask, render_template, request, jsonify
import json
import os

app = Flask(__name__)
FILE = "students.json"

def load_data():
    """Load student data from JSON file with error handling"""
    if os.path.exists(FILE):
        try:
            with open(FILE, "r") as f:
                data = json.load(f)
                # Ensure data is a list
                if not isinstance(data, list):
                    return []
                return data
        except (json.JSONDecodeError, IOError):
            return []
    return []

def save_data(data):
    """Save student data to JSON file"""
    try:
        with open(FILE, "w") as f:
            json.dump(data, f, indent=4)
        return True
    except IOError:
        return False

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/students', methods=['GET'])
def get_students():
    """Get all students with optional search query"""
    query = request.args.get('q', '').lower().strip()
    students = load_data()
    
    if query:
        students = [
            s for s in students 
            if query in s.get('reg_no', '').lower() or query in s.get('name', '').lower()
        ]
    
    return jsonify({"data": students, "count": len(students)})

@app.route('/api/students', methods=['POST'])
def add_student():
    """Add a new student"""
    try:
        new_student = request.json
        
        # Validate required fields
        if not new_student:
            return jsonify({"success": False, "message": "No data provided"}), 400
        
        reg_no = new_student.get('reg_no', '').strip()
        name = new_student.get('name', '').strip()
        grade = new_student.get('grade', '').strip()
        
        if not reg_no:
            return jsonify({"success": False, "message": "Registration number is required"}), 400
        
        if not name:
            return jsonify({"success": False, "message": "Student name is required"}), 400
        
        if not grade:
            return jsonify({"success": False, "message": "Grade is required"}), 400
        
        students = load_data()
        
        # Check for duplicate registration number
        if any(s.get('reg_no') == reg_no for s in students):
            return jsonify({"success": False, "message": f"Registration number '{reg_no}' already exists"}), 400
        
        students.append({
            "reg_no": reg_no,
            "name": name,
            "grade": grade
        })
        
        if save_data(students):
            return jsonify({"success": True, "message": "Student added successfully"}), 201
        else:
            return jsonify({"success": False, "message": "Failed to save data"}), 500
            
    except Exception as e:
        return jsonify({"success": False, "message": f"Server error: {str(e)}"}), 500

@app.route('/api/students/<reg_no>', methods=['PUT'])
def update_student(reg_no):
    """Update an existing student"""
    try:
        updated_info = request.json
        
        if not updated_info:
            return jsonify({"success": False, "message": "No data provided"}), 400
        
        name = updated_info.get('name', '').strip()
        grade = updated_info.get('grade', '').strip()
        
        if not name:
            return jsonify({"success": False, "message": "Student name is required"}), 400
        
        if not grade:
            return jsonify({"success": False, "message": "Grade is required"}), 400
        
        students = load_data()
        found = False
        
        for s in students:
            if s.get('reg_no') == reg_no:
                s['name'] = name
                s['grade'] = grade
                found = True
                break
        
        if not found:
            return jsonify({"success": False, "message": f"Student with registration '{reg_no}' not found"}), 404
        
        if save_data(students):
            return jsonify({"success": True, "message": "Student updated successfully"})
        else:
            return jsonify({"success": False, "message": "Failed to save data"}), 500
            
    except Exception as e:
        return jsonify({"success": False, "message": f"Server error: {str(e)}"}), 500

@app.route('/api/students/<reg_no>', methods=['DELETE'])
def delete_student(reg_no):
    """Delete a student"""
    try:
        students = load_data()
        original_length = len(students)
        students = [s for s in students if s.get('reg_no') != reg_no]
        
        if len(students) == original_length:
            return jsonify({"success": False, "message": f"Student with registration '{reg_no}' not found"}), 404
        
        if save_data(students):
            return jsonify({"success": True, "message": "Student deleted successfully"})
        else:
            return jsonify({"success": False, "message": "Failed to save data"}), 500
            
    except Exception as e:
        return jsonify({"success": False, "message": f"Server error: {str(e)}"}), 500

# Initialize with sample data if file doesn't exist
def init_sample_data():
    """Create sample data if the JSON file doesn't exist"""
    if not os.path.exists(FILE):
        sample_students = [
            {"reg_no": "REG-2024-001", "name": "Emma Watson", "grade": "A"},
            {"reg_no": "REG-2024-002", "name": "Liam Chen", "grade": "B"},
            {"reg_no": "REG-2024-003", "name": "Sofia Rodriguez", "grade": "A"},
            {"reg_no": "REG-2024-004", "name": "Oliver Kim", "grade": "C"},
            {"reg_no": "REG-2024-005", "name": "Isabella Garcia", "grade": "B"}
        ]
        save_data(sample_students)

# Initialize sample data
init_sample_data()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)