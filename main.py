from fastapi import FastAPI,Path,HTTPException,Query
import json
from pydantic import BaseModel,Field,computed_field
from fastapi.responses import JSONResponse
from typing import Annotated,Literal,Optional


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
        

class UpdatePatient(BaseModel):

    name: Annotated[Optional[str], Field(default = None)]
    city: Annotated[Optional[str], Field(default = None)]
    age: Annotated[Optional[int], Field(default = None,gt =0)]
    gender: Annotated[Optional[Literal['male', 'female', 'others']], Field(default = None)]
    height: Annotated[Optional[float], Field(gt=0,default=None)]
    weight: Annotated[Optional[float], Field(gt=0,default=None)]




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
# create
@app.post("/create")
def create_patient(patient:Patient):

    data = load_data()

    if patient.id in data:
        raise HTTPException(status_code=400,detail = "patient already exists")
    
    data[patient.id]=patient.model_dump(exclude=['id'])

    save_data(data)

    return JSONResponse(status_code=201, content={'message':'patient created successfully'})

#update
@app.put("/edit/{patient_id}")
def update_patient(patient_id:str,patient_update:UpdatePatient):

    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404,detail="patient does not exist")
    
    existing_info = data[patient_id]

    updated_info = patient_update.model_dump(exclude_unset=True)

    for key,value in updated_info.items():
        existing_info[key] = value

    existing_info['id'] = patient_id
    pydantic_obj = Patient(**existing_info)
    patient_updated_data = pydantic_obj.model_dump(exclude=['id'])

    data[patient_id] = patient_updated_data

    save_data(data)

    return JSONResponse(status_code=200,content={'message' : 'Updated Successfull'})


@app.delete('/delete/{patient_id}')
def delete_patient(patient_id:str):

    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404,detail="Patient does not exist")
    
    del data[patient_id]

    save_data(data)

    return JSONResponse(status_code=200,content={'message':'Patient Deleted'})