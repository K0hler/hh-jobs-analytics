"""
Test script to verify the HH Jobs Analytics DAG structure
"""
import sys
import os
from pathlib import Path

# Add the project root to the Python path so we can import modules
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

def test_dag_structure():
    """Test the DAG structure without running the actual tasks"""
    try:
        # Import the DAG file to verify its syntax and structure
        from src.airflow.dags.hh_jobs_pipeline import dag
        
        print(f"DAG ID: {dag.dag_id}")
        print(f"DAG Description: {dag.description}")
        
        # В Airflow 2.4+ используется schedule вместо schedule_interval
        try:
            print(f"DAG Schedule: {dag.schedule_interval}")
        except AttributeError:
            print(f"DAG Schedule: {dag.schedule}")
        
        print(f"DAG Start Date: {dag.default_args.get('start_date')}")
        print(f"Number of tasks: {len(dag.tasks)}")
        
        # Print task details
        print("\nTasks in the DAG:")
        for task in dag.tasks:
            print(f"  - {task.task_id} (Type: {type(task).__name__})")
            
        # Print task dependencies
        print("\nTask Dependencies:")
        for task in dag.tasks:
            if task.downstream_list:
                downstream_tasks = [t.task_id for t in task.downstream_list]
                print(f"  {task.task_id} -> {downstream_tasks}")
            else:
                print(f"  {task.task_id} -> (no downstream tasks)")
        
        print("\nDAG structure is valid!")
        return True
        
    except Exception as e:
        print(f"Error testing DAG structure: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_dag_structure()
    if success:
        print("\n[DAG structure test passed!]")
    else:
        print("\n[DAG structure test failed!]")
        sys.exit(1)