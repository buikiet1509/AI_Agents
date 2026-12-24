import datetime 

def days_between(date1: str, date2: str) -> int:
    """
    Calculate the number of days between two dates.

    Args:
        date1 (str): The first date in 'YYYY-MM-DD' format.
        date2 (str): The second date in 'YYYY-MM-DD' format.

    Returns:
        int: The number of days between the two dates.
    """
    # Convert string dates to datetime objects
    d1 = datetime.datetime.strptime(date1, "%Y-%m-%d")
    d2 = datetime.datetime.strptime(date2, "%Y-%m-%d")
    
    # Calculate the difference in days
    delta = abs((d2 - d1).days)
    
    return delta

