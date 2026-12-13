code might look ugly, this is my first interaction with python scripting

spider crawls a url , parses its html tags and extract both links and images, for each link, it recursively extracts more data from the webpage. the content is extracted to a dump folder based on the path you specify.


spider.py is not scoped, do not run or you may be blocked if the website you scrape somehow redirect to an external url
```USAGE: ./spider.py --url "example.com" --recursive --depth 2 --path "./dumps"``` 
