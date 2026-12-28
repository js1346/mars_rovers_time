import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import csv


def scrape_site(listOfRovers): #scraper jest do konkretnej strony, dlatego jej nie przekazujemy w argumencie
    url='https://mimuw.edu.pl/~xi/mars-rovers/index.html'
    shortUrl='https://mimuw.edu.pl/~xi/mars-rovers/'
    response=requests.get(url)
    soup=BeautifulSoup(response.text,'html.parser')

    linksOnMainSite=[a['href'] for a in soup.find_all('a',href=True)]
    #soup.find_all zwraca wszystkie tagi typu a, ktore maja w sobie linki
    # a[href] wybiera z kazdego taga/u link

    roverSite={}
    for el in listOfRovers:
        for link in linksOnMainSite:
            if el in link:
                roverSite[el]=urljoin(shortUrl,link)
                break
    
    columns=['rover_color','day','x','y','weather','finding'] 
    data=[]
    roverDays = {rover: set() for rover in listOfRovers}
    
    with open('data.csv', mode='r', newline='', encoding='utf-8') as file:
        for row in csv.DictReader(file):
            roverDays[row['rover_color']].add(row['day'])

    with open ('data.csv',mode='a',newline='',encoding='utf-8') as file:
        #podobno warto dac newline='', ale na linuksie powinno zadzialac bez
        writer=csv.DictWriter(file,fieldnames=columns)
        for rover in listOfRovers: #obracamy sie sekwencyjnie po 5 lazikach i scrapeujemy kazda strone
                                        #przez 20 minut powinien sie caly proces wykonac
                                        #nawet wiele razy :)
                
                try:
                    response=requests.get(roverSite[rover],timeout=10)
                    response.raise_for_status()
                except requests.RequestException as e:
                    print(f"Blad {e}")
                    continue
                text=response.text
                soup=BeautifulSoup(text,'html.parser')
                tbody=soup.find_all("tbody")

                listOfTrs=[]
                for el in tbody: #ta petla wykona sie raz, wiecj est ok
                    listOfTrs=el.find_all('tr')

                for el in listOfTrs:
                    cells=[t.get_text(strip=True) for t in el.find_all('td')] 
                    if cells[0] not in roverDays[rover]: # dla kazdej komórki znajdujemy informacje glebowe
                        dt=soup.find("dt",string=f"Day {cells[0]}") #jest jeden taki string oraz zawsze po nim jest dd
                        dd = dt.find_next_sibling("dd") #find next sibling znajduje nastepny najblizszy znacznik o danej zawartosci
                        text=dd.get_text()

                        if('rock' in text): cells.append("1")
                        elif('ice' in text): cells.append("2")
                        elif('sulfur' in text): cells.append("3")
                        elif('gold' in text): cells.append("4")
                        else:cells.append("0")

                        data={'rover_color':rover,'day':cells[0],'x':cells[1],
                            'y':cells[2],'weather':cells[3],'finding':cells[4]}
                        writer.writerow(data)
                        roverDays[rover].add(cells[0])
            
scrape_site( ['black','blue','orange','teal','navy'])
