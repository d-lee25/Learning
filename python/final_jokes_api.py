#!/usr/bin/env python
# coding: utf-8

# In[1]:


import requests as req
import pandas as pd
from datetime import datetime
from pymongo import MongoClient
import pymongo


# In[2]:


#url
url = 'https://sv443.net/jokeapi/category/Programming'
client = MongoClient()
db = client['Final_project']
collection = db['jokes']


# In[21]:


#get api
def get_joke_data():
    response = req.get(url)
    json_data = response.json()
#response - use to check for error 400/401
#response.json() - output current data

#get total document count
    total_documents = collection.count()

    if(response.json()['type'] == 'single'):
        category = response.json()['category']
        _id = response.json()['id']
        joke = response.json()['joke']
        j_type = response.json()['type']
        
        collection.update_many({'id': response.json()['id']},{'$set':{"category": category, "id": _id,"type": j_type,"joke": joke}}, 
        upsert = True)
        
      
    else:
        category = response.json()['category']
        j_type = response.json()['type']
        setup = response.json()['setup']
        delivery = response.json()['delivery']
        _id = response.json()['id']
        collection.update_many({'id': response.json()['id']},{'$set':{"category": category,"delivery" : delivery,"id": _id,"type": j_type,"setup": setup}}, 
        upsert = True)
        
    
    if (collection.count() == total_documents):
        print('No changes to database, %s stored.' %total_documents)
        
    else: 
        new_total = collection.count()
        print('Document added, there are  %s documents stored.' %new_total)


# In[4]:





# In[24]:


get_joke_data()


# In[ ]:




