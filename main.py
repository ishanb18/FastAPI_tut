from fastapi import FastAPI,Path,HTTPException,Query
import json
app = FastAPI()

def load_data():
    with open('patients.json','r') as f:
        data = json.load(f)
    return data

@app.get("/")
def hello():
    return {'message':'Patient Managment Sysytem API'}

@app.get("/about")
def about():
    return {'message': 'An API to manage patients records'}

@app.get("/view")
def view():
    data = load_data()
    return data
# path parameters
@app.get("/patient/{patient_id}")
def patient_view(patient_id:str = Path(...,description="Patient ID in Database",example = "P001")):

    data = load_data()

    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404,detail = 'Patient Not Found')

# query parameters

@app.get("/sort")
def sort(sort_by : str = Query(...,description="Sort on the basis of height , weight or bmi"), order : str = Query('asc',description="sort in asc or desc order")):

    valid_sort = ['height','weight','bmi']
    if sort_by not in valid_sort:
        raise HTTPException(status_code=400,detail=f"Invalid sort_by choose from {valid_sort}")
    if order not in ['asc','desc']:
        raise HTTPException(status_code=400,detail="Invalid order select from asc or desc")
    
    data = load_data()
    sorted_order = True if order == 'desc' else False

    sorted_data = sorted(data.values(),key = lambda x:x.get(sort_by,0),reverse=sorted_order)
    return sorted_data
