tool_get_current_time = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current date and time",
            "parameters": {
                "type": "object",
                "properties": {}
            },
            "required": []
        }
    }
]

tool_days_between = [
    {
        "type": "function",
        "function": {
            "name": "days_between",
            "description": "Calculate the number of days between two dates.",
            "parameters": {
                "type": "object",
                "properties": {
                    "date1": {
                        "type": "string",
                        "description": "The first date in 'YYYY-MM-DD' format."
                    },
                    "date2": {
                        "type": "string",
                        "description": "The second date in 'YYYY-MM-DD' format."
                    }
                },
                "required": ["date1", "date2"]
            }
        }
    }
]
