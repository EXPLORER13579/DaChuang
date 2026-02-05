import csv
import random

Num_Students=100000#规定总人数
Max_follow=50

Grades=["大一","大二","大三","大四","研一","研二","研三","博士"]#年级
Majors=["计算机","新闻","会计","美术","通信","医学","法学","土木","英语","生物","电气","体育"]#专业
Interest=["绘画","编程","动漫","足球","羽毛球","音乐","天文","围棋","缝纫","骑行","剪纸","种植","机械","舞蹈","跑步"]#爱好
Labels=["社恐星人","社交牛逼症","熬夜的神","早睡早起","吃货","宅属性","高冷","镇圈大佬","可爱","美少女","幽默"]
def generate_data():
 with open('users.csv','w',newline='',encoding='utf-8')as f:
  writer=csv.writer(f)
  writer.writerow(['uid','info'])#写排头
  for uid in range(1,Num_Students+1):
      g=random.choice(Grades)
      m=random.choice(Majors)
      i=" ".join(random.sample(Interest,k=random.randint(1,5)))
      l=random.choice(Labels)
      info=f"年级:{g},专业:{m},爱好:{i},标签:{l}"
      writer.writerow([uid,info])#写入信息
 print("学生信息生成完毕")

 with open('edges.csv','w',newline='',encoding='utf-8')as f:
   writer = csv.writer(f)
   writer.writerow(['source', 'target'])#写排头
   for source in range(1,Num_Students+1):
       Num_target=random.randint(0,Max_follow)#取个数
       targets=[]
       while len(targets)<Num_target:
           t=random.randint(1,Num_Students)#取号
           if t!=source and t not in targets:#除去自己，不重复关注
              targets.append(t)
       targets_string="|".join(map(str,targets))#化数字为文字
       writer.writerow([source,targets_string])#写入信息
 print("学生关注列表生成完毕")

if __name__ == "__main__":
  generate_data()
