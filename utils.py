import os
import pandas as pd
from datetime import datetime

def load_query(file_name: str) -> str:
    with open(f"queries/{file_name}", "r") as f:
        return f.read()

def store_payload_to_tables(raw_data, output_dir="data"):
    """
    Store Vendor PO data into two structures: AmazonPurchaseOrder and AmazonPurchaseOrderItem.
    Outputs as CSV files as requested.
    """
    if not raw_data or 'payload' not in raw_data:
        return None

    orders = raw_data['payload'].get('orders') or raw_data['payload'].get('purchaseOrders', [])
    
    order_data = []
    item_data = []

    for po in orders:
        details = po.get('orderDetails') or po.get('purchaseOrderDetails', {})
        items = details.get('items', [])
        
        # 1. AmazonPurchaseOrder Table Mapping
        # po_id: purchaseOrderNumber
        # purchase_date: orderDetails.purchaseOrderDate
        # last_update_date: orderDetails.purchaseOrderStateChangedDate
        # shipping_address: shipToParty.partyId
        # currency_code: empty or items[0].listPrice.currencyCode
        # amount_total: sum(items.orderedQuantity.amount)
        
        po_id = po.get('purchaseOrderNumber')
        purchase_date = details.get('purchaseOrderDate')
        last_update_date = details.get('purchaseOrderStateChangedDate')
        shipping_address = details.get('shipToParty', {}).get('partyId')
        
        currency_code = ""
        total_quantity = 0
        
        for idx, item in enumerate(items):
            if idx == 0:
                currency_code = item.get('listPrice', {}).get('currencyCode') or item.get('netCost', {}).get('currencyCode', "")
            
            qty = item.get('orderedQuantity', {}).get('amount', 0)
            total_quantity += qty
            
            # 2. AmazonPurchaseOrderItem Table Mapping
            # pk_az_po_item_id: amazonProductIdentifier
            # quantity_ordered: orderedQuantity.amount
            # currency_code: netCost/listPrice.currencyCode
            # item_price: netCost.amount
            # buying_cost: listPrice.amount
            
            item_data.append({
                'po_id': po_id, # Added for relational link
                'pk_az_po_item_id': item.get('amazonProductIdentifier'),
                'quantity_ordered': qty,
                'currency_code': item.get('netCost', {}).get('currencyCode') or item.get('listPrice', {}).get('currencyCode'),
                'item_price': item.get('netCost', {}).get('amount'),
                'buying_cost': item.get('listPrice', {}).get('amount')
            })

        order_data.append({
            'po_id': po_id,
            'purchase_date': purchase_date,
            'last_update_date': last_update_date,
            'shipping_address': shipping_address,
            'currency_code': currency_code,
            'amount_total': total_quantity
        })

    if not order_data:
        return None

    os.makedirs(output_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Save AmazonPurchaseOrder
    df_order = pd.DataFrame(order_data)
    order_csv = os.path.join(output_dir, f"AmazonPurchaseOrder_{timestamp}.csv")
    df_order.to_csv(order_csv, index=False)
    
    # Save AmazonPurchaseOrderItem
    df_item = pd.DataFrame(item_data)
    item_csv = os.path.join(output_dir, f"AmazonPurchaseOrderItem_{timestamp}.csv")
    df_item.to_csv(item_csv, index=False)
    
    return {
        "order_csv": order_csv,
        "item_csv": item_csv
    }
