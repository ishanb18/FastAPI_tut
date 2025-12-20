from fastapi import FastAPI,Path,HTTPException,Query
import json
from pydantic import BaseModel,Field,computed_field
from fastapi.responses import JSONResponse
from typing import Annotated,Literal


app = FastAPI()

def load_data():
    with open('patients.json','r') as f:
        data = json.load(f)
    return data

def save_data(data):
    with open('patients.json','w') as f:
        json.dump(data,f)

class Patient(BaseModel):

    id: Annotated[str, Field(..., description='ID of the patient', examples=['P001'])]
    name: Annotated[str, Field(..., description='Name of the patient')]
    city: Annotated[str, Field(..., description='City where the patient is living')]
    age: Annotated[int, Field(..., gt=0, lt=120, description='Age of the patient')]
    gender: Annotated[Literal['male', 'female', 'others'], Field(..., description='Gender of the patient')]
    height: Annotated[float, Field(..., gt=0, description='Height of the patient in mtrs')]
    weight: Annotated[float, Field(..., gt=0, description='Weight of the patient in kgs')]

    @computed_field
    @property
    def bmi(self) -> float:
        bmi = round(self.weight/(self.height**2),2)
        return bmi
    
    @computed_field
    @property
    def verdict(self) -> str:

        if self.bmi < 18.5:
            return 'Underweight'
        elif self.bmi < 25:
            return 'Normal'
        elif self.bmi < 30:
            return 'Normal'
        else:
            return 'Obese'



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

@app.post("/create")
def create_patient(patient:Patient):

    data = load_data()

    if patient.id in data:
        raise HTTPException(status_code=400,detail = "patient already exists")
    
    data[patient.id]=patient.model_dump(exclude=['id'])

    save_data(data)

    return JSONResponse(status_code=201, content={'message':'patient created successfully'})