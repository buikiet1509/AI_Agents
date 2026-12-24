import datetime 

def get_current_time():
    # Get the current date and time
    now = datetime.datetime.now()
    
    # Format the date and time as a string
    current_time = now.strftime("%Y-%m-%d %H:%M:%S")
    
    return current_time

