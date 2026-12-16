
from fastapi import FastAPI, HTTPException
from dataclasses import asdict

from models import Task
from schemas import TaskCreate, TaskUpdate, TaskResponse

app = FastAPI(title="task-manager")

tasks: dict[int, Task] = {} # In-memory dataset


@app.post("/tasks", response_model=TaskResponse)#first endpoint to create a task
def create_task(task_data: TaskCreate):

    # Convert Pydantic model to dictionary
    data = task_data.model_dump()

    # Generate a new task ID
    task_id = max(tasks.keys(), default=0) + 1

    # Create a frozen Task instance
    new_task = Task(
        task_id=task_id,
        **data  #distribute the dictionary into the Task dataclass
    )

    # Store the task
    tasks[task_id] = new_task

    # Convert dataclass to dictionary
    response_data = asdict(new_task)

    # Return Pydantic response
    return TaskResponse(**response_data)



@app.get("/tasks", response_model=list[TaskResponse])
def get_tasks():

    result = []

    for task in tasks.values():

        task_data = asdict(task) #to convert the dataclass instance to a dictionary

        response = TaskResponse(**task_data)

        result.append(response)

    return result


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):

    if task_id not in tasks:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    del tasks[task_id]

    return {
        "message": "Task deleted successfully"
    }



@app.patch("/tasks/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, update_data: TaskUpdate):

    # Check if task exists
    if task_id not in tasks:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    
    existing_task = tasks[task_id]

    updates = update_data.model_dump(exclude_unset=True)

  
    existing_data = asdict(existing_task)   # Convert existing dataclass to dictionary

    
    merged_data = {**existing_data, **updates} # Merge old data with new updates

    updated_task = Task(**merged_data)

   
    tasks[task_id] = updated_task  # Replace the old task

  
    response_data = asdict(updated_task)   # Convert to dictionary

    return TaskResponse(**response_data)


