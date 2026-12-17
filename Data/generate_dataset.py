import pandas as pd
import numpy as np
from faker import Faker
import random
from datetime import datetime, timedelta
from pathlib import Path
import zipfile
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
SEED=42
OUT=Path(__file__).resolve().parent
START=datetime(2025,6,1); END=datetime(2026,12,1)
random.seed(SEED); rng=np.random.default_rng(SEED); Faker.seed(SEED); fake=Faker('en_IN')
def frame(rows, cols): return pd.DataFrame(rows,columns=cols.split())
def cities(): return frame([(1,'Indore','Madhya Pradesh','Central'),(2,'Lucknow','Uttar Pradesh','North'),(3,'Delhi','Delhi','North'),(4,'Noida','Uttar Pradesh','North'),(5,'Bangalore','Karnataka','South'),(6,'Hyderabad','Telangana','South')],'city_id city_name state region')
def stores():
    locations=[['Vijay Nagar:452010','Palasia:452001','Rau:453331'],['Gomti Nagar:226010','Aliganj:226024','Hazratganj:226001'],['Dwarka:110075','Rohini:110085','Saket:110017','Laxmi Nagar:110092'],['Sector 18:201301','Sector 62:201309','Sector 137:201305'],['Indiranagar:560038','Koramangala:560034','Whitefield:560066','Jayanagar:560041'],['Gachibowli:500032','Kukatpally:500072','Banjara Hills:500034']]
    rows=[]
    for c,ls in enumerate(locations,1):
        for l in ls:
            n,p=l.split(':'); rows.append((len(rows)+1,'QuickKart '+n,c,p,'2025-03-01','Dark Store'))
    return frame(rows,'store_id store_name city_id pincode store_opening_date store_type')
def categories():
    names=['Fruits & Vegetables','Dairy & Breakfast','Snacks & Munchies','Beverages','Personal Care','Household Essentials','Bakery','Staples','Instant Food','Baby Care','Frozen Food','Meat & Seafood']; return frame([(i+1,n,['Fresh Food','Grocery','Non-food'][0 if i in [0,1,6,11] else 2 if i in [4,5,9] else 1]) for i,n in enumerate(names)],'category_id category_name parent_category')
# Each entry: product, brand, pack, INR price. Explicit catalog, no invented variants.
CATALOG=[
'Banana|Fresh Farm|6 pcs|45;Apple Royal Gala|Fresh Farm|500 g|125;Tomato|Fresh Farm|500 g|35;Potato|Fresh Farm|1 kg|45;Onion|Fresh Farm|1 kg|55;Spinach|Fresh Farm|250 g|30;Carrot|Fresh Farm|500 g|48;Cucumber|Fresh Farm|500 g|38;Mango|Fresh Farm|1 kg|160;Lemon|Fresh Farm|250 g|45;Ginger|Fresh Farm|100 g|22;Garlic|Fresh Farm|200 g|55;Capsicum|Fresh Farm|250 g|40;Cauliflower|Fresh Farm|1 pc|55;Coriander|Fresh Farm|100 g|18',
'Toned Milk|Amul|500 ml|28;Full Cream Milk|Amul|1 L|70;Curd|Mother Dairy|400 g|45;Paneer|Amul|200 g|95;Butter|Amul|100 g|60;Eggs|Eggoz|6 pcs|85;Cheese Slices|Britannia|200 g|145;Greek Yogurt|Epigamia|90 g|65;Oats|Quaker|500 g|105;Corn Flakes|Kelloggs|475 g|195;Muesli|Yoga Bar|400 g|299;Lassi|Amul|200 ml|25;Ghee|Amul|500 ml|330;Buttermilk|Mother Dairy|200 ml|15;Peanut Butter|Pintola|350 g|199',
'Classic Chips|Lays|52 g|20;Masala Chips|Lays|52 g|20;Kurkure Masala|Kurkure|90 g|30;Aloo Bhujia|Haldirams|200 g|55;Moong Dal|Haldirams|200 g|60;Salted Peanuts|Haldirams|200 g|65;Popcorn|ACT II|60 g|35;Dark Chocolate|Amul|150 g|160;Dairy Milk|Cadbury|50 g|50;Oreo Cookies|Cadbury|120 g|35;Good Day|Britannia|200 g|45;Nachos|Cornitos|150 g|99;Trail Mix|Happilo|200 g|249',
'Cola|Coca-Cola|750 ml|45;Pepsi|Pepsi|750 ml|45;Sprite|Sprite|750 ml|45;Mango Drink|Maaza|600 ml|40;Orange Juice|Real|1 L|125;Mixed Fruit Juice|Tropicana|1 L|135;Mineral Water|Bisleri|1 L|20;Soda|Kinley|750 ml|25;Energy Drink|Red Bull|250 ml|125;Coconut Water|Paper Boat|200 ml|50;Tea|Tata Tea|250 g|135;Instant Coffee|Nescafe|50 g|185;Green Tea|Tetley|25 bags|155',
'Toothpaste|Colgate|150 g|105;Toothbrush|Oral-B|1 pc|55;Soap|Dove|100 g|65;Shampoo|Clinic Plus|175 ml|110;Conditioner|Dove|180 ml|210;Face Wash|Himalaya|100 ml|155;Body Lotion|Nivea|200 ml|245;Sanitary Pads|Whisper|15 pcs|180;Hand Wash|Dettol|200 ml|85;Deodorant|Nivea|150 ml|225;Hair Oil|Parachute|200 ml|95;Razor|Gillette|1 pc|85',
'Dishwash Gel|Vim|500 ml|115;Detergent Powder|Surf Excel|1 kg|145;Floor Cleaner|Lizol|500 ml|105;Toilet Cleaner|Harpic|500 ml|105;Glass Cleaner|Colin|500 ml|110;Garbage Bags|Beco|30 pcs|125;Tissue Roll|Origami|4 pcs|155;Scrub Pad|Scotch-Brite|3 pcs|60;Laundry Liquid|Ariel|1 L|245;Aluminium Foil|Freshwrapp|9 m|95;Mosquito Repellent|Goodknight|45 ml|85;Air Freshener|Godrej aer|220 ml|155',
'White Bread|Britannia|400 g|45;Brown Bread|Modern|400 g|55;Multigrain Bread|English Oven|400 g|75;Pav|Harvest Gold|6 pcs|40;Burger Buns|Modern|4 pcs|55;Croissant|Bakers Dozen|2 pcs|110;Rusk|Britannia|200 g|50;Chocolate Muffin|Winkies|2 pcs|65;Pizza Base|English Oven|2 pcs|65;Garlic Bread|Bakers Dozen|200 g|120;Fruit Cake|Britannia|150 g|60;Khari|Local Bakery|200 g|70',
'Atta|Aashirvaad|5 kg|285;Basmati Rice|India Gate|1 kg|145;Toor Dal|Tata Sampann|1 kg|175;Moong Dal|Tata Sampann|500 g|95;Chana Dal|Fortune|500 g|65;Sugar|Madhur|1 kg|55;Salt|Tata Salt|1 kg|28;Sunflower Oil|Fortune|1 L|145;Mustard Oil|Dhara|1 L|165;Turmeric|Everest|100 g|45;Red Chilli Powder|MDH|100 g|65;Garam Masala|Everest|100 g|95;Poha|24 Mantra|500 g|65;Suji|Rajdhani|500 g|45',
'Masala Noodles|Maggi|70 g|15;Atta Noodles|Maggi|72 g|25;Cup Noodles|Nissin|70 g|55;Pasta|Bambino|500 g|95;Instant Upma|MTR|80 g|45;Instant Poha|MTR|80 g|45;Ready Dal Makhani|Haldirams|300 g|125;Ready Rajma|MTR|300 g|115;Soup|Knorr|50 g|55;Pasta Sauce|Veeba|250 g|125;Instant Dosa Mix|Gits|200 g|75;Vermicelli|Bambino|400 g|65',
'Baby Diapers M|Pampers|20 pcs|399;Baby Diapers L|MamyPoko|20 pcs|425;Baby Wipes|Himalaya|72 pcs|155;Baby Soap|Johnson’s|75 g|65;Baby Shampoo|Johnson’s|200 ml|175;Baby Lotion|Sebamed|100 ml|425;Baby Powder|Himalaya|100 g|110;Baby Oil|Johnson’s|200 ml|225;Baby Cereal|Nestle Cerelac|300 g|285;Diaper Rash Cream|Himalaya|50 g|135',
'Frozen Peas|Safal|500 g|95;French Fries|McCain|420 g|145;Aloo Tikki|McCain|400 g|145;Veg Nuggets|ITC Master Chef|300 g|175;Vanilla Ice Cream|Amul|750 ml|175;Chocolate Ice Cream|Kwality Walls|700 ml|225;Frozen Corn|Safal|500 g|110;Veg Momos|Prasuma|400 g|235;Chicken Nuggets|Venky’s|400 g|245;Frozen Paratha|Haldirams|400 g|125;Frozen Samosa|McCain|400 g|155',
'Chicken Breast|FreshToHome|500 g|245;Chicken Curry Cut|FreshToHome|500 g|185;Chicken Drumsticks|Licious|500 g|255;Mutton Curry Cut|Licious|500 g|475;Rohu Fish|FreshToHome|500 g|245;Prawns|Licious|250 g|325;Chicken Sausage|Venky’s|250 g|165;Fish Fillet|FreshToHome|250 g|275;Chicken Mince|Licious|500 g|265;Seer Fish|FreshToHome|500 g|525;Chicken Salami|Prasuma|200 g|185']
def products():
    rows=[]
    for c,cat in enumerate(CATALOG,1):
        for s in cat.split(';'):
            n,b,u,p=s.split('|'); p=int(p); rows.append((len(rows)+1,n,c,b,u,p,round(p*rng.uniform(.64,.86),2),c in [1,2,7,11,12]))
    return frame(rows,'product_id product_name category_id brand unit selling_price cost_price is_perishable')
def customers():
    rows=[]
    for i in range(60000):
        g=random.choices(['Male','Female','Other'],[49,50,1])[0]; name=fake.name_male() if g=='Male' else fake.name_female() if g=='Female' else fake.name(); rows.append((i+1,name,g,int(np.clip(rng.normal(34,11),18,75)),int(rng.choice(6,p=[.12,.12,.22,.13,.23,.18]))+1,random.choices(['Organic','Referral','Google Ads','Social Media','Influencer','Offline'],[30,25,18,17,5,5])[0]))
    return frame(rows,'customer_id customer_name gender age city_id acquisition_channel')
def order_counts():
    # 24k single, 18k double, 18k higher; exact total by distributing remaining demand.
    counts=np.array([1]*24000+[2]*18000+[3]*18000); extra=200000-counts.sum(); weights=rng.lognormal(0,1.35,18000); counts[42000:]+=rng.multinomial(extra,weights/weights.sum()); rng.shuffle(counts); return counts

def transactions(cust,st,prod):
    orders=[]; items=[]; payments=[]; sessions=[]; reviews=[]; signups=[]; counts=order_counts(); bycity={c:g.store_id.tolist() for c,g in st.groupby('city_id')}; pools={c:g.product_id.to_numpy() for c,g in prod.groupby('category_id')}; prices=prod.selling_price.to_numpy(); names=prod.product_name.to_numpy(); days=(END-START).days; dates=[START+timedelta(days=i) for i in range(days)]; w=np.array([(1.28 if d.weekday()>=5 else 1)*(1.15 if d.day<=7 else 1)*(1.35 if (d.month in [10,11] and 15<=d.day<=31) else 1) for d in dates]); oid=0; city_values=cust.city_id.to_numpy(); weighted={}
    for c,pool in pools.items():
        for premium in [False,True]:
            ww=np.array([(1/(j+2)**.65)*(1.8 if premium and prices[p-1]>150 else 1) for j,p in enumerate(pool)]); weighted[c,premium]=ww.tolist()
    for idx,n in enumerate(counts):
        cid=idx+1; city=int(city_values[idx]); store=random.choice(bycity[city]); span=min(days,max(int(n*random.choice([2,4,7,15,30])),random.randint(25,150))); start=random.randint(0,days-span); ww=w[start:start+span]; chosen=np.sort(rng.choice(np.arange(start,start+span),size=n,replace=n>span,p=ww/ww.sum())); signup=dates[int(chosen[0])]-timedelta(days=random.randint(0,45)); signups.append(signup.date().isoformat()); theme=random.choices([[1,2,7,8],[3,4,9],[4,5,6],[1,8,12],[2,9,11],[5,6,10]],[35,20,15,12,12,6])[0]; favorites=[int(random.choice(pools[c])) for c in theme]; deal=random.random()<.18; premium=random.random()<.12
        for day in chosen:
            oid+=1; dt=dates[int(day)]+timedelta(hours=random.choices([7,9,12,15,18,20,22],[10,15,12,10,20,23,10])[0],minutes=random.randrange(60),seconds=random.randrange(60)); status=random.choices(['Delivered','Cancelled','Payment Failed'],[94,4,2])[0]; method=random.choices(['UPI','Cash on Delivery','Card','Wallet'],[65,18,12,5])[0]; method='UPI' if status=='Payment Failed' and method=='Cash on Delivery' else method; k=min(10,1+int(rng.poisson(3.4 if premium else 2.5))); selected=set()
            while len(selected)<k:
                if random.random()<.35: p=random.choice(favorites)
                else:
                    c=random.choice(theme) if random.random()<.8 else random.randint(1,12); pool=pools[c]; p=int(random.choices(pool,weights=weighted[c,premium])[0])
                selected.add(p)
            subtotal=0
            for p in sorted(selected):
                q=random.choices([1,2,3,4],[72,22,5,1])[0]; price=int(prices[p-1]); disc=round(q*price*random.choice([.05,.1,.15]),2) if random.random()<(.55 if deal else .17) else 0; line=round(q*price-disc,2); subtotal+=line; items.append((len(items)+1,oid,p,q,price,disc,line))
            discount=round(subtotal*.08,2) if deal or random.random()<.12 else 0; fee=0 if subtotal>=499 else random.choice([15,20,25,30]); tax=round(fee*.18,2); total=round(subtotal-discount+fee+tax,2); dtype=random.choices(['Express','Standard'],[80,20])[0]; delivery=random.randint(9,28) if dtype=='Express' else random.randint(25,55); orders.append((oid,cid,store,dt,status,method,dtype,delivery if status=='Delivered' else None,fee,discount,tax,total)); refund=0; paid=total; ps='Successful'
            if status=='Payment Failed': ps='Failed'; paid=0
            elif status=='Cancelled':
                if method=='Cash on Delivery' or random.random()<.35: ps='Voided'; paid=0
                else: ps='Refunded'; refund=total
            elif random.random()<.025: refund=round(total*random.choice([.15,.25,.5,1]),2); ps='Refunded' if refund==total else 'Partially Refunded'
            payments.append((oid,oid,ps,method,dt+timedelta(seconds=30),paid,refund)); sessions.append((len(sessions)+1,cid,dt-timedelta(minutes=8),random.choice(['Android','iOS','Web']),random.randint(8,18),k+random.randint(1,12),k,True))
            if status=='Delivered' and random.random()<.16 and dt<END-timedelta(days=3):
                p=random.choice(sorted(selected)); rating=random.choices([1,2,3,4,5],[2,3,10,30,55])[0]; msg=random.choice({1:['Poor quality','Not satisfied'],2:['Packaging needs improvement','Below expectations'],3:['Average quality','Okay for the price'],4:['Good quality','Fresh and well packed'],5:['Excellent quality','Would buy again']}[rating]); reviews.append((len(reviews)+1,cid,oid,p,rating,msg+' - '+names[p-1],dt+timedelta(days=random.randint(1,2))))
        for _ in range(random.randint(1,4)):
            dt=dates[random.randint(max(0,(signup-START).days),days-1)]+timedelta(hours=random.randint(7,23)); sessions.append((len(sessions)+1,cid,dt,random.choice(['Android','iOS','Web']),random.randint(1,15),random.randint(1,20),random.randint(0,1),False))
    cust['signup_date']=signups; cust=cust[['customer_id','customer_name','gender','age','city_id','signup_date','acquisition_channel']]
    return cust,frame(orders,'order_id customer_id store_id order_date order_status payment_method delivery_type delivery_time_minutes delivery_fee discount_amount tax_amount total_amount'),frame(items,'order_item_id order_id product_id quantity unit_price item_discount line_total'),frame(payments,'payment_id order_id payment_status payment_method transaction_date transaction_amount refund_amount'),frame(sessions,'session_id customer_id session_date platform session_duration_minutes products_viewed cart_additions checkout_completed'),frame(reviews,'review_id customer_id order_id product_id rating review_text review_date')
def campaigns(cust,orders):
    rows=[]; links=[]
    for i,d in enumerate(pd.date_range(START,END-timedelta(days=1),freq='MS'),1):
        end=d+pd.offsets.MonthEnd(0); channel=random.choice(['Push Notification','Email','Google Ads','Social Media','Referral']); rows.append((i,d.strftime('%b %Y')+' Grocery Savings',channel,d.date(),end.date(),random.randint(50000,250000))); active=orders.loc[(orders.order_date>=d)&(orders.order_date<end+timedelta(days=1)),'customer_id'].unique(); eligible=cust.loc[cust.signup_date<=str(end.date()),'customer_id'].to_numpy(); targets=rng.choice(eligible,min(2200,len(eligible)),replace=False); aset=set(active); signup=cust.set_index('customer_id').signup_date
        for c in targets: links.append((len(links)+1,int(c),i,'Converted' if c in aset else 'Not Converted','Acquisition' if signup[c]>=str(d.date()) else 'Retention'))
    return frame(rows,'campaign_id campaign_name campaign_channel start_date end_date campaign_budget'),frame(links,'customer_campaign_id customer_id campaign_id conversion_status acquisition_or_retention')
FK={'customers':{'city_id':'cities'},'stores':{'city_id':'cities'},'products':{'category_id':'categories'},'orders':{'customer_id':'customers','store_id':'stores'},'order_items':{'order_id':'orders','product_id':'products'},'payments':{'order_id':'orders'},'customer_sessions':{'customer_id':'customers'},'customer_reviews':{'customer_id':'customers','order_id':'orders','product_id':'products'},'customer_campaigns':{'customer_id':'customers','campaign_id':'marketing_campaigns'}}
def documentation(t):
    wb=Workbook(); ws=wb.active; ws.title='Data Dictionary'; ws.append(['Table','Column','SQL type','Key','Description']); sql=[]
    money={'selling_price','cost_price','delivery_fee','discount_amount','tax_amount','total_amount','unit_price','item_discount','line_total','transaction_amount','refund_amount','campaign_budget'}
    for name,df in t.items():
        defs=[]
        for j,c in enumerate(df.columns):
            typ='BIGINT' if c.endswith('_id') else 'DECIMAL(12,2)' if c in money else 'TIMESTAMP' if c in ['order_date','transaction_date','session_date','review_date'] else 'DATE' if c.endswith('_date') else 'BOOLEAN' if c in ['is_perishable','checkout_completed'] else 'INTEGER' if c in ['age','quantity','rating','delivery_time_minutes','session_duration_minutes','products_viewed','cart_additions'] else 'VARCHAR(255)'; key='PK' if j==0 else 'FK' if c in FK.get(name,{}) else ''; desc=c.replace('_',' ').capitalize(); desc={'item_discount':'Total discount for entire line, INR','discount_amount':'Additional order-level discount, INR','tax_amount':'Illustrative tax on delivery fee; product prices tax inclusive','total_amount':'Sum of net lines less order discount plus fee and tax','transaction_amount':'Gross captured amount; zero for failed or voided payments','refund_amount':'Amount returned from captured payment','delivery_time_minutes':'Actual delivery duration; null for non-delivered orders','conversion_status':'Target customer placed an order during campaign window'}.get(c,desc); ws.append([name,c,typ,key,desc]); defs.append(f'    {c} {typ}'+(' PRIMARY KEY' if j==0 else '' if c=='delivery_time_minutes' else ' NOT NULL')+(f' REFERENCES {FK[name][c]}({c})' if key=='FK' else ''))
        sql.append(f'CREATE TABLE {name} (\n'+',\n'.join(defs)+'\n);')
    for cell in ws[1]: cell.font=Font(bold=True,color='FFFFFF'); cell.fill=PatternFill('solid',fgColor='17365D')
    for i,w in enumerate([25,29,22,12,95],1): ws.column_dimensions[get_column_letter(i)].width=w
    ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions; wb.save(OUT/'data_dictionary.xlsx'); (OUT/'database_schema.sql').write_text('\n\n'.join(sql))
def validate(t):
    o=t['orders']; it=t['order_items']; p=t['payments']; c=t['customers']; r=t['customer_reviews']; counts=o.groupby('customer_id').size(); report=[]
    def check(label,ok):
        report.append(f'{label}: {"PASS" if ok else "FAIL"}'); assert ok,label
    for name,df in t.items():
        report.append(f'{name}: {len(df):,} records'); check(name+' PK',df.iloc[:,0].is_unique and df.iloc[:,0].notna().all())
        for col,parent in FK.get(name,{}).items(): check(name+'.'+col+' FK',df[col].isin(t[parent].iloc[:,0]).all())
    check('Exact counts',len(o)==200000 and len(c)==60000 and len(t['products'])==150 and len(t['stores'])==20 and len(t['cities'])==6 and len(t['categories'])==12); check('Repeat requirements',.5<=(counts>=2).mean()<=.65 and (counts>=3).sum()>=15000); check('Line totals',np.allclose(it.quantity*it.unit_price-it.item_discount,it.line_total)); check('Order totals',np.allclose(it.groupby('order_id').line_total.sum().reindex(o.order_id).to_numpy()-o.discount_amount+o.delivery_fee+o.tax_amount,o.total_amount)); check('Basket sizes',it.groupby('order_id').size().between(1,10).all()); check('Positive quantities and prices',(it.quantity>0).all() and (it.unit_price>=0).all()); check('Signup before order',(o.order_date>=pd.to_datetime(o.customer_id.map(c.set_index('customer_id').signup_date))).all()); check('Order window',o.order_date.between(START,END,inclusive='left').all()); check('Review products',pd.MultiIndex.from_frame(r[['order_id','product_id']]).isin(pd.MultiIndex.from_frame(it[['order_id','product_id']])).all()); check('Review customer and status',(r.customer_id==r.order_id.map(o.set_index('order_id').customer_id)).all() and (r.order_id.map(o.set_index('order_id').order_status)=='Delivered').all()); check('Payment amounts',((p.transaction_amount==o.total_amount)|(p.transaction_amount==0)).all() and (p.refund_amount<=p.transaction_amount).all()); check('Payment method',(p.payment_method==o.payment_method).all()); check('Store city',(o.store_id.map(t['stores'].set_index('store_id').city_id)==o.customer_id.map(c.set_index('customer_id').city_id)).all()); report += [f'Repeat customers: {(counts>=2).sum():,}',f'Repeat percentage: {(counts>=2).mean():.2%}',f'Customers with 3+ orders: {(counts>=3).sum():,}',f'Gross order value INR: {o.total_amount.sum():,.2f}',f'Gross captured transaction value INR: {p.transaction_amount.sum():,.2f}',f'Net captured after refunds INR: {(p.transaction_amount-p.refund_amount).sum():,.2f}',f'Cancelled orders: {(o.order_status=="Cancelled").sum():,}',f'Refunded orders (full or partial): {(p.refund_amount>0).sum():,}','Synthetic data; prices are illustrative. Product prices include tax; only delivery fee tax is separately modeled. Payment records represent final payment outcomes, not an event ledger. Campaign conversion indicates observed order during campaign, not causal attribution.']; result='\n'.join(report); (OUT/'data_quality_report.txt').write_text(result); print(result)
def main():
    ci,st,ca,pr,cu=cities(),stores(),categories(),products(),customers(); print('Catalog:',len(pr),flush=True); cu,o,it,p,s,r=transactions(cu,st,pr); m,cc=campaigns(cu,o); t=dict(cities=ci,stores=st,categories=ca,products=pr,customers=cu,orders=o,order_items=it,payments=p,customer_sessions=s,customer_reviews=r,marketing_campaigns=m,customer_campaigns=cc); validate(t); documentation(t)
    for name,df in t.items(): df.to_csv(OUT/f'{name}.csv',index=False,chunksize=50000)
    with zipfile.ZipFile(OUT.parent/'QuickKart_Raw_Dataset.zip','w',zipfile.ZIP_DEFLATED) as z:
        for f in sorted(OUT.iterdir()):
            if f.is_file() and f.suffix!='.zip': z.write(f,OUT.name+'/'+f.name)
if __name__=='__main__': main()
