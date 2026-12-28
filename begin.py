import csv



def begin(): #scraper jest do konkretnej strony, dlatego jej nie przekazujemy w argumencie
    
    columns=['rover_color','day','x','y','weather','finding'] 

    with open ('data.csv',mode='w',newline='',encoding='utf-8') as file:
        writer=csv.DictWriter(file,fieldnames=columns)
        writer.writeheader()
        
begin()
