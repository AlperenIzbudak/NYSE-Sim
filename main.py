general_list=list()
file=open("input.txt","r")
for line in file:
    general_list.append(line.split())
file.close()

current_market=dict()#sell emirlerini burada topluyoruz
buy_commands=dict()#buy emirlerini burada topluyoruz
cur_volume=dict()#anlık saate göre total_volume topluyor o yüzden current_volume
cur_volume_by_id=dict()#anlık saate göre her user_id için total volume topluyor
output=list()#outputa yazdıracaklarımızı yapılan matchinge göre iki timestampi de tutarak depoluyor

def order_converter(general_list):
    buylist=list()
    selllist=list()
    for line in general_list:#bütün orderları sell ve buy olarak iki listeye ayırıyoruz
        if line[4]=="Buy":
            buylist.append(line)
        elif line[4]=="Sell":
            selllist.append(line)
    
    for i in range(len(buylist)):#bubble sorting yaparak sırasıyla saat,stock_name,price,id ye göre sıralıyor:::
        for j in range(len(buylist)-1-i):
            if buylist[j][0]==buylist[j+1][0]:
                if buylist[j][3]>buylist[j+1][3]:
                    templine=buylist[j]
                    buylist[j]=buylist[j+1]
                    buylist[j+1]=templine
                elif buylist[j][3]==buylist[j+1][3]:
                    if float(buylist[j][6])<float(buylist[j+1][6]):
                        templine=buylist[j]
                        buylist[j]=buylist[j+1]
                        buylist[j+1]=templine
                    elif float(buylist[j][6])==float(buylist[j+1][6]):
                        if int(buylist[j][1])>int(buylist[j+1][1]):
                            templine=buylist[j]
                            buylist[j]=buylist[j+1]
                            buylist[j+1]=templine

    for i in range(len(selllist)):#bubble sorting yaparak sırasıyla saat,stock_name,price,id ye göre sıralıyor:::
        for j in range(len(selllist)-1-i):
            if selllist[j][0]==selllist[j+1][0]:
                if selllist[j][3]>selllist[j+1][3]:
                    templine=selllist[j]
                    selllist[j]=selllist[j+1]
                    selllist[j+1]=templine
                elif selllist[j][3]==selllist[j+1][3]:
                    if float(selllist[j][6])>float(selllist[j+1][6]):
                        templine=selllist[j]
                        selllist[j]=selllist[j+1]
                        selllist[j+1]=templine
                    elif float(selllist[j][6])==float(selllist[j+1][6]):
                        if int(selllist[j][1])>int(selllist[j+1][1]):
                            templine=selllist[j]
                            selllist[j]=selllist[j+1]
                            selllist[j+1]=templine
    general_list=buylist+selllist #iki sıralı listeyi toplayarak tekrar vakite göre sıralıyor ama aynı anda yapılacak işlemler için sıkıntı çıkarabiliyor. Bunu 162. satırda outputu modifiye ederek düzelticez.
    for i in range(len(general_list)):#burada iki lilsteyi sıralıyor üstte belirttiğim gibi. Yine bubble sorint ama sadece saate bakıyor zaten diğerleri önceden sıralanmıştı.
        for j in range(len(general_list)-1-i):
            if general_list[j][0]>general_list[j+1][0]:
                templine=general_list[j]
                general_list[j]=general_list[j+1]
                general_list[j+1]=templine
    
    return general_list#sonuç olarak sıralı iki listenin birleşimini döndürdü.
    
def transactions(input_):#input olarak order_converterdan liste alıcak.
    global output,current_market,buy_commands,cur_volume,cur_volume_by_id
    for transaction_line in range(len(input_)):#her satır için spesifik bilgileri aşağıdaki gibi depoluyor.
        uniq_command_order=transaction_line#uniqe command order dictionarye kaydederken keylerin birbirine karışmaması için var.
        transaction=input_[transaction_line] 
        date=transaction[0][:10]
        time=(transaction[0][11:]).replace("-",":")
        user_id=int(transaction[1])
        user_name=transaction[2]
        stock_name=transaction[3]
        order_type=transaction[4]
        number_of_share=int(transaction[5])
        price=float(transaction[6])
        default_time=transaction[0]
        
        if order_type=="Sell":
            current_market.update({uniq_command_order:[user_id,stock_name,price,number_of_share,user_name,default_time]})#ilk önce anlık markete ekliyoruz emirimizi
            able_to_sell=dict()
            for command in buy_commands.keys():#able to sell diye açtığımız dict e gelen sell emirinin eşleşebileceği buy orderları atıyoruz
                if stock_name==buy_commands[command][1]:
                    details=buy_commands[command]
                    if  details[0]!=user_id and details[2]>=price: #id ve price kontrol ediliyor
                        able_to_sell.update({command:details})

            while number_of_share>0 and len(able_to_sell)>0: #burada eşleşebileceği liste bitene kadar ya da number of share bitene kadar matcihngler yapılıyor                
                prior_command=list(able_to_sell.keys())[0]
                if able_to_sell[prior_command][3]>number_of_share:#satılmak istenen share satılabilecek en mantıklı ilk buy emirinin shareinden büyükse, output listemize: yazdırılacak satırı, şuanki zamanı, emirin eşleştiği emirin timestampini, şuanki user_id yi ve emirin eşleştiği user_id yi atıyoruz.                     
                    buy_commands[prior_command][3]-=number_of_share                       
                    output.append([f"{able_to_sell[prior_command][4]} bought {number_of_share} {stock_name} for {price} USD from {user_name} on {date} at {time}\n", default_time,buy_commands[prior_command][-1],user_id,buy_commands[prior_command][0]])
                    number_of_share=0                        
                    current_market.pop(uniq_command_order)                        
                    continue
                elif able_to_sell[prior_command][3]==number_of_share:#satılmak istenen share satılabilecek en mantıklı ilk buy emirinin share ine eşitse, output listemize: yazdırılacak satırı, şuanki zamanı, emirin eşleştiği emirin timestampini, şuanki user_id yi ve emirin eşleştiği user_id yi atıyoruz.                     
                    output.append([f"{able_to_sell[prior_command][4]} bought {number_of_share} {stock_name} for {price} USD from {user_name} on {date} at {time}\n", default_time,buy_commands[prior_command][-1],user_id,buy_commands[prior_command][0]])
                    number_of_share=0
                    buy_commands.pop(prior_command)
                    current_market.pop(uniq_command_order)
                    continue
                else:#satılmak istenen share satılabilecek en mantıklı ilk buy emirinin shareinden küçükse, output listemize: yazdırılacak satırı, şuanki zamanı, emirin eşleştiği emirin timestampini, şuanki user_id yi ve emirin eşleştiği user_id yi atıyoruz.                     
                    sold_share=able_to_sell[prior_command][3]
                    output.append([f"{able_to_sell[prior_command][4]} bought {sold_share} {stock_name} for {price} USD from {user_name} on {date} at {time}\n", default_time,buy_commands[prior_command][-1],user_id,buy_commands[prior_command][0]])
                    buy_commands.pop(prior_command)
                    able_to_sell.pop(prior_command)
                    current_market[uniq_command_order][3]-=sold_share
                    number_of_share-=sold_share
                    continue

        elif order_type=="Buy":
            buy_commands.update({uniq_command_order:[user_id,stock_name,price,number_of_share,user_name,default_time]})#ilk önce anlık buy_command e ekliyoruz emirimizi
            able_to_buy=dict()
            for command in current_market.keys():#able to buy diye açtığımız dict e gelen buy emirinin eşleşebileceği sell orderları atıyoruz
                if current_market[command][1]==stock_name:
                    details=current_market[command]
                    if details[0]!=user_id and details[2]<=price:#id ve price kontrol ediliyor
                        able_to_buy.update({command:details})

            while number_of_share>0 and len(able_to_buy)>0:#burada eşleşebileceği liste bitene kadar ya da number of share bitene kadar matcihngler yapılıyor
                prior_command=list(able_to_buy.keys())[0]
                if able_to_buy[prior_command][3]>number_of_share:#alınmak istenen share alınabilecek en mantıklı ilk sell emirinin shareinden büyükse, output listemize: yazdırılacak satırı, şuanki zamanı, emirin eşleştiği emirin timestampini, şuanki user_id yi ve emirin eşleştiği user_id yi atıyoruz.                     
                    current_market[prior_command][3]-=number_of_share                    
                    output.append([f"{user_name} bought {number_of_share} {stock_name} for {able_to_buy[prior_command][2]} USD from {able_to_buy[prior_command][4]} on {date} at {time}\n", default_time,current_market[prior_command][-1],user_id,current_market[prior_command][0]])
                    number_of_share=0
                    buy_commands.pop(uniq_command_order)
                    continue                    
                elif able_to_buy[prior_command][3]==number_of_share:#alınmak istenen share alınabilecek en mantıklı ilk sell emirinin share ine eşitse, output listemize: yazdırılacak satırı, şuanki zamanı, emirin eşleştiği emirin timestampini, şuanki user_id yi ve emirin eşleştiği user_id yi atıyoruz.  
                    output.append([f"{user_name} bought {number_of_share} {stock_name} for {able_to_buy[prior_command][2]} USD from {able_to_buy[prior_command][4]} on {date} at {time}\n", default_time,current_market[prior_command][-1],user_id,current_market[prior_command][0]])
                    number_of_share=0
                    buy_commands.pop(uniq_command_order)
                    current_market.pop(prior_command)
                    continue
                else:#alınmak istenen share alınabilecek en mantıklı ilk sell emirinin shareinden küçükse, output listemize: yazdırılacak satırı, şuanki zamanı, emirin eşleştiği emirin timestampini, şuanki user_id yi ve emirin eşleştiği user_id yi atıyoruz.  
                    bought_share=able_to_buy[prior_command][3]
                    output.append([f"{user_name} bought {bought_share} {stock_name} for {able_to_buy[prior_command][2]} USD from {able_to_buy[prior_command][4]} on {date} at {time}\n", default_time,current_market[prior_command][-1],user_id,current_market[prior_command][0]])
                    current_market.pop(prior_command)
                    able_to_buy.pop(prior_command)
                    number_of_share-=bought_share
                    buy_commands[uniq_command_order][3]-=bought_share
                    continue

        cur_volume.update({default_time:0})#inputtaki her line sonunda current volume güncelliyor
        for i in buy_commands.keys():#keyimiz default time
            cur_volume[default_time]+=(buy_commands[i][2])*buy_commands[i][3]#price*share
        for i in current_market.keys():
            cur_volume[default_time]+=(current_market[i][2])*current_market[i][3]#price*share
        
        for i in buy_commands.keys():#inputtaki her satırdan satırdan sonra default time, user id ekleyerek o zamana kadar olan bütün user_idleri dict te topluyoruz
            cur_volume_by_id.update({(default_time,buy_commands[i][0]):0})
        for i in current_market.keys():
            cur_volume_by_id.update({(default_time,current_market[i][0]):0})
        
        for i in buy_commands.keys():#bu kısımda her line sonrası biraz önce eklediğimiz default_time,user_id ye o andaki volumeunu topluyoruz
            cur_volume_by_id[(default_time,buy_commands[i][0])]+=(buy_commands[i][2])*buy_commands[i][3]#price*share
        for i in current_market.keys():
            cur_volume_by_id[(default_time,current_market[i][0])]+=(current_market[i][2])*current_market[i][3]#price*share

    for i in range(len(output)):#daha önceden bahsettiğimiz oututtaki hatayı burada verilen iki timestampleri karşılaştırarak tekrar dan düzenliyoruz.
        for j in range(len(output)-i-1):#gene bubble sorting kullanıyoruz.
            if output[j][1]==output[j+1][1]:
                if output[j][2]>output[j+1][2]:
                    temp=output[j]
                    output[j]=output[j+1]
                    output[j+1]=temp
    realoutput=""#asıl çıktımız bu olucak ve burada sadece satırlarımız yazıcak.
    for line in output:
        realoutput+=line[0]#outputtaki linelearın ilk elemanını daha önce saf satır olarak eklemiştik şimdi onu kullanıyoruz
    print(realoutput)#ödevde terminale yazdırmamz istenilmiş?
    return realoutput

out=open("output.txt","w")
out.write(transactions(order_converter(general_list)))#sıralanmış inputumuzu transactionsa atıp outputunu da write ediyoruz.
out.close()

def total_executed_volume(time):
    global output
    total_value=0
    for line in output:
        line_time=line[1]
        if line_time<=time:#output listemizde eklediğimiz default time fonskiyonda girieln time dan küçükse, oraadaki bolume u total valueye ekliyoruz.
            total_value+=int(line[0].split()[2])*(float(line[0].split()[5]))# price * share
    return round(total_value)
        
def executed_user_volume(user_id,time):
    global output
    total_value=0
    for line in output:
        line_time=line[1]
        if line_time<=time: #output listemizde eklediğimiz default time fonskiyonda girieln time dan küçükse, oraadaki bolume u total valueye ekliyoruz.
            if user_id==line[-1] or user_id==line[-2]: #output listemizdeki son iki eleman aynı zamanda matching userların id leri idi. Eğer fonksiyona girilen id bunlardan birine eşitse price * share ile total value yu topluyoruz.
                total_value+=int(line[0].split()[2])*(float(line[0].split()[5]))
    return round(total_value)

def total_remaining_volume(time): #transactions fonksiyonunda cur_volume mantığını açıklamıştım şimdi o dict i kullanıyoruz.
    real_time=""
    global cur_volume

    if list(cur_volume.keys())[-1]<=time:#buradaki önemli nokta saati güzel seçebilmesi, max saatten fazlayse ya da spesifik olarak iki saatin arasındaysa burada onu girilen saatten küçük en büyük saate eşitlilyoruz.
        real_time=list(cur_volume.keys())[-1]
    elif list(cur_volume.keys())[0]>time:
        return 0
    else:
        for i in range(len(cur_volume.keys())-1):
            time_1=list(cur_volume.keys())[i]
            time_2=list(cur_volume.keys())[i+1]
            
            if time_1<=time and time_2>time:
                real_time=time_1
                break
    return round(cur_volume[real_time])

def remaining_user_volume(user_id,time):#transactions fonksiyonunda cur_volume_by_id mantığını açıklamıştım şimdi o dict i kullanıyoruz.
    real_time=""
    global cur_volume_by_id
    if list(cur_volume_by_id.keys())[-1][0]<=time:#buradaki önemli nokta saati güzel seçebilmesi, max saatten fazlayse ya da spesifik olarak iki saatin arasındaysa burada onu girilen saatten küçük en büyük saate eşitlilyoruz.
        real_time=list(cur_volume_by_id.keys())[-1][0]
    elif list(cur_volume_by_id.keys())[0][0]>time:
        return 0
    else:
        for i in range(len(cur_volume_by_id.keys())-1):
            time_1=list(cur_volume_by_id.keys())[i][0]
            time_2=list(cur_volume_by_id.keys())[i+1][0]
            
            if time_1<=time and time_2>time:
                real_time=time_1
                break

    return round(cur_volume_by_id[(real_time,user_id)])
