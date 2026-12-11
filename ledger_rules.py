import re


DINING_EVIDENCE = re.compile(r'餐饮|餐厅|外卖订单|点餐|堂食|永和大王|茶百道|café', re.I)
PARKING_EVIDENCE = re.compile(r'〔车牌〕|停车|临停|车库')


def is_clear_dining(merchant, description):
    text = f'{merchant} {description}'
    return bool(DINING_EVIDENCE.search(text) and not PARKING_EVIDENCE.search(text))


def fully_refunded_entry_ids(records):
    indexed = {record['id']: record for record in records}
    excluded = set()
    for purchase in records:
        links = purchase.get('refundIds') or []
        if purchase.get('flow') != '支出' or purchase.get('cents', 0) <= 0 or not links:
            continue
        if len(set(links)) != len(links) or any(link not in indexed for link in links):
            continue
        refunds = [indexed[link] for link in links]
        if not all(refund.get('isRefund') and refund.get('originalId') == purchase['id']
                   and refund.get('bookMonth') for refund in refunds):
            continue
        if purchase.get('bookMonth') and sum(refund['cents'] for refund in refunds) == purchase['cents']:
            excluded.update([purchase['id'], *links])
    return excluded
