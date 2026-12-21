import datetime
from django.contrib import messages
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models.query_utils import Q
from django.http import HttpResponseRedirect, HttpResponse
from django.http.response import JsonResponse
from django.shortcuts import redirect, render, get_object_or_404
from sgt_App.models import Entries, Firm, CashHistory, DieselHistory, RtgsHistory
from django.contrib.auth.decorators import login_required
from sgt_App import forms
import xlwt
from django.template.loader import get_template
from xhtml2pdf import pisa
from django.db.models import Sum
from decimal import Decimal


# Create your views here.
@login_required
def firm_view(request):
    firm_name = Firm.objects.all()
    return render(request, 'company_index.html',{'firm_name': firm_name})
@login_required
def index_view(request, id):
    firm_name = Firm.objects.filter(id=id)
    return render(request, 'index.html', {'firm_name': firm_name[0], "firm_id": id})


def logout_view(request):
    return render(request, "logout.html")


# Entry CRUD Operations---------------------------------------------------------
@login_required
def view_entry(request):
    id = request.GET.get("id")
    #print("cancel",id)
    entry = Entries.objects.filter(firm_name=id).order_by('-id')
    #entry = Entries.objects.order_by('-lr_no')
    paginator = Paginator(entry, 10)
    page = request.GET.get('page')
    sum = entry.aggregate(Sum('total_balance'))
    #sum = Entries.objects.aggregate(Sum('total_balance'))
    try:
        post = paginator.page(page)
    except PageNotAnInteger:
        post = paginator.page(1)
    except EmptyPage:
        post = paginator.page(paginator.num_pages)
    my_dict = {'entry': entry, 'post': post, 'page': page, 'total_sum': sum['total_balance__sum'], 'firm_id': id}
    return render(request, 'list.html', context=my_dict)

@login_required
def add_entry(request):
    if request.method == 'GET':
        id = request.GET.get("id")
        firm_name = Firm.objects.filter(id=id)
        # print("firm_id", id)
        form = forms.AddEntryForm()
        # print('230')
        return render(request, 'add_entry1.html', {'form': form, 'firm_name': firm_name[0]})

    if request.method == 'POST':
        firm_id = request.POST.get("id")
        # print("my firm id is ::", firm_id)
        form = forms.AddEntryForm(request.POST)
        if form.is_valid():
            date = form.cleaned_data['date']
            lr_no = form.cleaned_data['lr_no']
            vehicle_no = form.cleaned_data['vehicle_no'].strip()
            location = form.cleaned_data['location'].strip()
            amount = float(form.cleaned_data['amount'])
            cash = float(form.cleaned_data['cash'])
            diesel = float(form.cleaned_data['diesel'])
            rtgs = float(form.cleaned_data['rtgs'])
            commission = float(form.cleaned_data['commission'])
            #frade = float(form.cleaned_data['frade'])
            company_frade = float(form.cleaned_data['company_frade'])
            status = form.cleaned_data['status']
            firm_name = form.cleaned_data['firm_name']

            total_balance = amount - (cash + diesel + rtgs + commission)
            # lr_no_exists = Entries.objects.filter(lr_no__icontains=lr_no).exists()
            Entries(date=date, firm_name=firm_name, lr_no=lr_no, vehicle_no=vehicle_no, location=location, amount=amount, cash=cash,
                    diesel=diesel, rtgs=rtgs, commission=commission, company_frade=company_frade,
                    status=status, total_balance=total_balance).save()
            
            # entries=Entries.objects.filter(date=date, firm_name=firm_name, lr_no=lr_no, vehicle_no=vehicle_no, location=location, amount=amount, cash=cash,
            #         diesel=diesel, rtgs=rtgs, commission=commission, company_frade=company_frade,
            #         status=status, total_balance=total_balance).order_by('-id').values('id')[:1]
            # entryID=None
            # print(entries)
            # for ent in entries:
            #     print(ent['id'])
            #     entryID=ent['id']
            entry = Entries.objects.last()
            # print(entry.id)

            ''' ************************** Storing cash/entry/date into CashHistory **********************'''

            cash_his = CashHistory()
            cash_his.cash_entry = entry
            cash_his.cash_history = cash
            cash_his.cash_date = date
            cash_his.save() 

            ''' ************************** Storing diesel/entry/date into DieselHistory **********************'''

            diesel_his = DieselHistory()
            diesel_his.diesel_entry = entry
            diesel_his.diesel_history = diesel
            diesel_his.diesel_date = date
            diesel_his.save()

            ''' ************************** Storing rtgs/entry/date into RtgsHistory **********************'''

            rtgs_his = RtgsHistory()
            rtgs_his.rtgs_entry = entry
            rtgs_his.rtgs_history = rtgs
            rtgs_his.rtgs_date = date
            rtgs_his.save()
            messages.success(request, 'Your entry has been successfully Inserted')
            return redirect('/view_entry1/{}'.format(firm_id))

        else:
            messages.success(request, 'This Lr No already exists in your data.')
            return HttpResponseRedirect('/add_entry')
@login_required
def view_entry1(request, firm_id):
    entry = Entries.objects.filter(firm_name=firm_id).order_by('-id')
    #firm_Id = Firm.objects.filter(id=firm_id)
    # entry_history = DieselHistory.objects.filter(diesel_entry=18)
    #entry = Entries.objects.order_by('-lr_no')
    paginator = Paginator(entry, 10)
    page = request.GET.get('page')
    sum = entry.aggregate(Sum('total_balance'))
    # entry_history = CashHistory.objects.filter(cash_entry=18)
    #sum = Entries.objects.aggregate(Sum('total_balance'))
    try:
        post = paginator.page(page)
    except PageNotAnInteger:
        post = paginator.page(1)
    except EmptyPage:
        post = paginator.page(paginator.num_pages)
    my_dict = {'entry': entry, 'post': post, 'page': page, 'total_sum': sum['total_balance__sum'], 'firm_id': firm_id}
    return render(request, 'list.html', context=my_dict)

@login_required
def entry_detail(request, lr_no):
    entry = get_object_or_404(Entries, id=lr_no)
    cash_detail  = CashHistory.objects.filter(cash_entry=lr_no).order_by("-cash_date") #here lr_no is an id
    diesel_detail = DieselHistory.objects.filter(diesel_entry=lr_no).order_by("-diesel_date")
    rtgs_detail = RtgsHistory.objects.filter(rtgs_entry=lr_no).order_by("-rtgs_date")
    return render(request, 'detail.html', {'entry': entry, 'cash_detail': cash_detail, 'diesel_detail': diesel_detail, 'rtgs_detail': rtgs_detail})

@login_required
def update_entry(request):
    firm_id = request.POST.get('u_id')
    #firm_id = request.POST.get("firm_id")
    update = Entries.objects.get(id=firm_id)
    form = forms.AddEntryForm(request.POST)
    return render(request, "update.html", {'update': update, 'form': form, 'firm_id': firm_id})

@login_required
def save_update(request):
    if request.method == "POST":
        id =  request.POST.get('id')
        #print("Before")
        date = request.POST.get('date')
        # print("update date", date)  
        #firm_name = request.POST.get('firm_name')
        lr_no = request.POST.get('lr_no')
        #print("lr;", lr_no)  
        vehicle_no = request.POST.get('vehicle_no').strip()
        #print("v no", vehicle_no)  
        location = request.POST.get('location').strip()
        amount = float(request.POST.get('amount'))
        cash = float(request.POST.get('cash'))
        diesel = float(request.POST.get('diesel'))
        rtgs = float(request.POST.get('rtgs'))
        commission = float(request.POST.get('commission'))
        #frade = float(request.POST.get('frade'))
        company_frade = float(request.POST.get('company_frade'))
        status = request.POST.get('status')
        total_balance = amount - (cash + diesel + rtgs + commission)
        Entry = Entries.objects.filter(id=id)
        #print(Entry.firm_name.id)
        Entry1 = Entries.objects.get(id=id)
        Entry.update(date=date, lr_no=lr_no, vehicle_no=vehicle_no, location=location, 
                amount=amount, cash=cash,diesel=diesel,rtgs=rtgs,commission=commission, 
                company_frade=company_frade, status=status, total_balance=total_balance)
        messages.success(request, 'Your entry has been successfully updated')
        return HttpResponseRedirect('/view_entry1/{}'.format(Entry1.firm_name.id))


# End Entry CRUD Opreation---------------------------------------------------------

# Delete---------------------------------------------------------
@login_required
def delete_go(request):
    entry = request.GET.get('delete')
    # print("delete", entry)
    get_firm_record = Entries.objects.get(id=entry)
    firm_id = get_firm_record.firm_name.id
    return render(request, 'delete.html', {'entry': entry, 'firm_id': firm_id})

@login_required
def delete_entry(request):
    x = request.GET.get('d_id')
    entry = Entries.objects.get(id=x)
    firm_id = entry.firm_name.id
    entry.delete()
    messages.success(request, "Record Deleted Successfully")
    return redirect('/view_entry1/{}'.format(firm_id))


# End Delete---------------------------------------------------------

# Date Search---------------------------------------------------------
@login_required
def showresult(request):
    if request.method == 'POST':
        firm_id = request.POST.get("firm_id")
        fromdate = request.POST.get('fromdate')
        todate = request.POST.get('todate')
        searchresult = Entries.objects.filter(firm_name=firm_id)
        #searchresult = searchresult.raw('select * from Entries')
        #print(searchresult.columns)
        searchresult = searchresult.raw(
            'select * from Entries where firm_name_id=%s and date between "' + fromdate + '" and "' + todate + '"',[firm_id])
        #print("My firm Id", firm_id)
        #print(search.firm_name)
        # searchresult = Entries.objects.filter(firm_name=firm_id).raw(
        #      'select id, date,firm_name_id, lr_no,vehicle_no,location,amount,cash,diesel,rtgs,commission,frade,company_frade,status from entries where date between "' + fromdate + '" and "' + todate + '"')
        #return HttpResponse('working Fine')      
        return render(request, 'date_search.html', {'search_results': searchresult, 'from_date': fromdate, 'to_date': todate, 'firm_id': firm_id})
    else:
        entry = Entries.objects.order_by('-lr_no')
        my_dict = {'search_results': entry}
        return render(request, 'search.html', context=my_dict)


# End Date Search---------------------------------------------------------


# Search---------------------------------------------------------
@login_required
def search(request):
    search = request.POST.get('search').strip()
    firm_id = request.POST.get('id')
    if search != '':
        entries = Entries.objects.filter(firm_name=firm_id)
        search1 = entries.filter(Q(status__iexact = search) | Q(lr_no__iexact=search)).order_by('-id')
        if not search1:
            search1 = entries.filter(vehicle_no__iexact = search)
            search1 = search1.filter(status__iexact = "pending").order_by("-id")
        sum_of_search_results = search1.aggregate(Sum('total_balance'))
        my_dict = {'search_results': search1, 'firm_id': firm_id, 'query': search, 'sum_of_search_results': sum_of_search_results['total_balance__sum']}
        return render(request, "search.html", context=my_dict)
    else:
        return HttpResponse("<h2>Empty spaces are not allowed.<h2>")


# Search---------------------------------------------------------

# Export Excel---------------------------------------------------------
@login_required
def export_excel(request):
    search = request.POST.get('excel')
    firm_id = request.POST.get('firm_id')
    entries = Entries.objects.filter(firm_name=firm_id)
    search_results = entries.filter(Q(status__iexact = search) | Q(vehicle_no__iexact = search) | Q(lr_no__iexact=search)).order_by('-lr_no')
    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = 'filename="entries.xls"' + \
                                      str(datetime.datetime.now()) + '.xls'

    wb = xlwt.Workbook(encoding='utf-8')
    ws = wb.add_sheet('Entries')  # this will make a sheet named Users Data

    # Sheet header, first row
    row_num = 0

    font_style = xlwt.XFStyle()
    font_style.font.bold = True

    columns = ['Date','Firm_name' ,'Lr_no', 'Vehicle_no', 'Location', 'Frade Amount', 'Cash', 'Diesel', 'RTGS', 'Commission', 'Total Balance', 'Status']

    for col_num in range(len(columns)):
        ws.write(row_num, col_num, columns[col_num], font_style)  # at 0 row 0 column

    # Sheet body, remaining rows
    font_style = xlwt.XFStyle()

    rows = search_results.values_list('date','firm_name__firm_name', 'lr_no', 'vehicle_no', 'location',
                                      'amount', 'cash', 'diesel', 'rtgs', 'commission', 'total_balance', 'status')
    for row in rows:
        row_num += 1
        for col_num in range(len(row)):
            ws.write(row_num, col_num, str(row[col_num]), font_style)

    wb.save(response)

    return response


# Excel Without Search(ALL SHEET)
@login_required
def export_excel_without_search(request):
    firm_id = request.GET.get("id")
    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = 'filename="entries.xls"' + \
                                      str(datetime.datetime.now()) + '.xls'

    wb = xlwt.Workbook(encoding='utf-8')
    ws = wb.add_sheet('Entries')  # this will make a sheet named Users Data

    # Sheet header, first row
    row_num = 0

    font_style = xlwt.XFStyle()
    font_style.font.bold = True

    columns = ['Date', 'Firm_name', 'Lr_no', 'Vehicle_no', 'Location', 'Frade Amount', 'Cash', 'Diesel', 'RTGS', 'Commission', 'Total Balance' 'Status']

    for col_num in range(len(columns)):
        ws.write(row_num, col_num, columns[col_num], font_style)  # at 0 row 0 column

    # Sheet body, remaining rows
    font_style = xlwt.XFStyle()

    rows = Entries.objects.filter(firm_name=firm_id).order_by('-lr_no').values_list('date', 'firm_name__firm_name', 'lr_no', 'vehicle_no', 'location',
                                                          'amount', 'cash', 'diesel', 'rtgs', 'commission', 'total_balance', 'status')
    #print(rows[1])
    for row in rows:
        row_num += 1
        for col_num in range(len(row)):
            ws.write(row_num, col_num, str(row[col_num]), font_style)

    wb.save(response)

    return response


# End Export Excel---------------------------------------------------------

# PDF(For all record)---------------------------------------------------------
@login_required
def pdf_report_all_create(request):
    firm_id = request.GET.get("id")
    entry = Entries.objects.filter(firm_name=firm_id).order_by('-id')
    cash = CashHistory.objects.select_related('cash_entry').order_by('-id')
    diesel = DieselHistory.objects.select_related('diesel_entry').order_by('-id')
    rtgs = RtgsHistory.objects.select_related('rtgs_entry').order_by('-id')
    template_path = 'pdf_detail.html'
    context = {
        'all_entry': entry,
        'cash': cash, 
        'diesel': diesel, 
        'rtgs': rtgs
        }
    # Create a Django response object, and specify content_type as pdf
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'filename="Shri_Ganesh_Transport.pdf"'
    # find the template and render it.
    template = get_template(template_path)
    html = template.render(context)

    # create a pdf
    pisa_status = pisa.CreatePDF(
        html, dest=response)
    # if error then show some funny view
    if pisa_status.err:
        return HttpResponse('We had some errors <pre>' + html + '</pre>')
    return response


# PDF(For Perticular Lr_no)---------------------------------------------------------
@login_required
def pdf_report_create(request, pk):
    entry = get_object_or_404(Entries, id=pk)
    cash_detail  = CashHistory.objects.filter(cash_entry=pk).order_by("-cash_date")
    diesel_detail = DieselHistory.objects.filter(diesel_entry=pk).order_by("-diesel_date")
    rtgs_detail = RtgsHistory.objects.filter(rtgs_entry=pk).order_by("-rtgs_date")
    template_path = 'pdf_detail.html'
    context = {'entry': entry,'cash_detail': cash_detail, 'diesel_detail': diesel_detail, 'rtgs_detail': rtgs_detail}
    # Create a Django response object, and specify content_type as pdf
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'filename="Shri_Ganesh_Transport.pdf"'
    # find the template and render it.
    template = get_template(template_path)
    html = template.render(context)

    # create a pdf
    pisa_status = pisa.CreatePDF(
        html, dest=response)
    # if error then show some funny view
    if pisa_status.err:
        return HttpResponse('We had some errors <pre>' + html + '</pre>')
    return response


# pdf(For Search Results)
@login_required
def pdf_report_for_search(request):
    search = request.POST.get('query')
    firm_id = request.POST.get('firm_id')
    entries = Entries.objects.filter(firm_name=firm_id)
    search1 = entries.filter(Q(status__iexact = search) | Q(lr_no__iexact=search)).order_by('-id')
    if not search1:
        search1 = entries.filter(vehicle_no__iexact = search)
        search1 = search1.filter(status__iexact = "pending").order_by('-id')
    sum_of_search_results = search1.aggregate(Sum('total_balance'))

    cash = CashHistory.objects.select_related('cash_entry').order_by('-id')
    diesel = DieselHistory.objects.select_related('diesel_entry').order_by('-id')
    rtgs = RtgsHistory.objects.select_related('rtgs_entry').order_by('-id')
    
    context = {
        'search_results': search1, 
        'firm_id': firm_id, 
        'query': search, 
        'sum_of_search_results': sum_of_search_results['total_balance__sum'],
        'cash': cash, 
        'diesel': diesel, 
        'rtgs': rtgs
    }
    template_path = 'pdf_detail.html'
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'filename="Shri_Ganesh_Transport.pdf"'
    # find the template and render it.
    template = get_template(template_path)
    html = template.render(context)

    # create a pdf
    pisa_status = pisa.CreatePDF(
        html, dest=response)
    # if error then show some funny view
    if pisa_status.err:
        return HttpResponse('We had some errors <pre>' + html + '</pre>')
    return response


# pdf(From Date/To Date)
@login_required
def from_to_date_pdf(request):
    firm_id = request.POST.get("firm_id")
    fromdate = request.POST.get('fromdate')
    todate = request.POST.get('todate')
    #print("Excel", fromdate, todate, type(fromdate))
    search_by_from_to_date = Entries.objects.raw(
        'select * from Entries where firm_name_id=%s and date between "' + fromdate + '" and "' + todate + '"',[firm_id])

    template_path = 'pdf_detail.html'
    context = {'search_results': search_by_from_to_date}
    # Create a Django response object, and specify content_type as pdf
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'filename="Shri_Ganesh_Transport.pdf"'
    # find the template and render it.
    template = get_template(template_path)
    html = template.render(context)

    # create a pdf
    pisa_status = pisa.CreatePDF(
        html, dest=response)
    # if error then show some funny view
    if pisa_status.err:
        return HttpResponse('We had some errors <pre>' + html + '</pre>')
    return response
# End PDF---------------------------------------------------------
@login_required
def add_popup_entry(request):
    entry_id = request.POST.get("id")
    col_name = request.POST.get("col_name")
    cash = Decimal(request.POST.get("cash"))
    date = request.POST.get("date")
    entry = Entries.objects.get(id=entry_id)
    # print(entry.id, entry.firm_name)
    if col_name == "cash":
        cash_his = CashHistory()
        # print(entry.cash, entry.rtgs, entry.diesel)
        cash_his.cash_entry = entry
        cash_his.cash_history = cash
        cash_his.cash_date = date
        cash_his.save()
        # print("before", entry.cash)
        entry.cash = entry.cash + cash
        # print("after", entry.cash)
        # print("Before", entry.total_balance)
    elif col_name == "diesel":
        diesel_his = DieselHistory()
        # print(entry.cash, entry.rtgs, entry.diesel)
        diesel_his.diesel_entry = entry
        diesel_his.diesel_history = cash
        diesel_his.diesel_date = date
        diesel_his.save()
        # print("before", entry.diesel)
        entry.diesel = entry.diesel + cash
        # print("after", entry.diesel)
        # print("Before", entry.total_balance)
    else:
        rtgs_his = RtgsHistory()
        # print(entry.cash, entry.rtgs, entry.diesel)
        rtgs_his.rtgs_entry = entry
        rtgs_his.rtgs_history = cash
        rtgs_his.rtgs_date = date
        rtgs_his.save()
        # print("before", entry.rtgs)
        entry.rtgs = entry.rtgs + cash
        # print("after", entry.rtgs)
        # print("Before", entry.total_balance)
    entry.total_balance = entry.amount - (entry.cash+ entry.diesel + entry.rtgs + entry.commission)
    # print("After total", entry.total_balance)
    entry.save()
    messages.success(request, 'Your entry has been successfully updated')
    return HttpResponseRedirect('/view_entry1/{}'.format(entry.firm_name.id))

@login_required
def view_cash_popup_entry(request):
    id = request.GET.get("eid")
    # print(id)
    entry_history = CashHistory.objects.filter(cash_entry=id).values().order_by("-id")
    if entry_history:
        return JsonResponse({'status':1, 'entry_history': list(entry_history)})
    else:
        return JsonResponse({'status':0})

@login_required
def view_diesel_popup_entry(request):
    id = request.GET.get("eid")
    # print(id)
    entry_history = DieselHistory.objects.filter(diesel_entry=id).values().order_by("-id")
    if entry_history:
        return JsonResponse({'status':1, 'entry_history': list(entry_history)})
    else:
        return JsonResponse({'status':0})
        
@login_required
def view_rtgs_popup_entry(request):
    id = request.GET.get("eid")
    # print(id)
    entry_history = RtgsHistory.objects.filter(rtgs_entry=id).values().order_by("-id")
    if entry_history:
        return JsonResponse({'status':1, 'entry_history': list(entry_history)})
    else:
        return JsonResponse({'status':0})        
