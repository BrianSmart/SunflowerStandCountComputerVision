from roboflow import Roboflow

rf = Roboflow(api_key='YOUR_ROBOFLOW_API_KEY')

workspaceId = 'phenotype-4ofsn'
projectId = 'stand-count-6ehcd'
project = rf.workspace(workspaceId).project(projectId)

project.upload(image_path="/mmfs1/projects/brent.hulke/PhenotypeImages/25_Moorhead/V4_jpg", num_retry_uploads=10)