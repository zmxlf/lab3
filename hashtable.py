

class HashTable():
    def __init__(self, hashfunc, m=16):
        self.hashfunc = hashfunc
        self.m = m
        self.sizze = 0
        self.elements = [ [] for i in range(m)]


    def insert(self,key, value):
        h = self.hashfunc(key)
        idx  = h% self.m
        elements = self.elements[idx]


        for i, (k, v) in enumerate(elements):
            if k == key:
                elements[i] = (key,value)
                return "UPDATED"

        
        elements.append((key,value))
        self.sizze+=1

        if self.sizze / self.m >0.75:
            self.resize(self.m*2)

        return "NEW"


    def resize(self,new_m):
        old_elements = self.elements
        self.m = new_m
        self.sizze = 0
        self.elements = [[] for i in range(new_m)]
        for element in old_elements:
            for k,v in element:
                idx = self.hashfunc(k) % self.m
                self.elements[idx].append((k, v))
                self.sizze += 1

    def find(self,key):
        h = self.hashfunc(key)
        idx  = h% self.m
        elements = self.elements[idx]

        for k,v in elements:
            if k==key:
                return v
        return None



    def erase(self,key):
        h = self.hashfunc(key)
        idx  = h% self.m
        elements = self.elements[idx]

        for i, (k,v) in enumerate(elements):
            if k==key:
                elements.pop(i)
                self.sizze-=1

                return "ERASED"

        return "NOT_FOUND"


    def size(self):
        return self.sizze

    def iter_sorted(self):
    # Собираем все пары и сортируем по ключу
        all_pairs = []
        for bucket in self.elements:
            all_pairs.extend(bucket)
        all_pairs.sort(key=lambda kv: kv[0])
        yield from all_pairs






  
    