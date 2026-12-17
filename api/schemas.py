from pydantic import BaseModel,ConfigDict
class Job(BaseModel):
 model_config=ConfigDict(extra='forbid')
 job_id:str|None=None; tenant_id:str; file_type:str; size_mb:float; protocol:str; source:str; region:str; job_start_ts:str; hour_of_day:int|None=None; day_of_week:int|None=None; concurrent_jobs:float; queue_depth:float; dest_latency_ms:float; chunk_size_mb:float; quota_warning:int
