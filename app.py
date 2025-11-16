from flask import Flask, render_template, request, redirect, url_for, flash
import os

app = Flask(__name__)
app.secret_key = 'replace-with-secure-key'

rooms = [
    {"id": 1, "name": "Standard Single", "type": "Single", "price": 1999, "quantity": 8, "img": "single.svg"},
    {"id": 2, "name": "Deluxe Double", "type": "Double", "price": 3499, "quantity": 5, "img": "double.svg"},
    {"id": 3, "name": "Executive Suite", "type": "Suite", "price": 5999, "quantity": 3, "img": "suite.svg"},
    {"id": 4, "name": "Family Room", "type": "Family", "price": 4999, "quantity": 4, "img": "family.svg"},
    {"id": 5, "name": "Presidential Suite", "type": "Luxury", "price": 9999, "quantity": 2, "img": "presidential.svg"},
    {"id": 6, "name": "Economy Twin", "type": "Twin", "price": 1799, "quantity": 6, "img": "twin.svg"},
    {"id": 7, "name": "Royal Deluxe", "type": "Luxury", "price": 6999, "quantity": 3, "img": "royal.svg"},
    {"id": 8, "name": "Garden View Room", "type": "Double", "price": 2799, "quantity": 5, "img": "garden.svg"},
    {"id": 9, "name": "Business Suite", "type": "Suite", "price": 6499, "quantity": 2, "img": "business.svg"},
    {"id": 10, "name": "Pool View Deluxe", "type": "Luxury", "price": 5599, "quantity": 3, "img": "pool.svg"},
    {"id": 11, "name": "Honeymoon Suite", "type": "Suite", "price": 7999, "quantity": 2, "img": "honeymoon.svg"},
    {"id": 12, "name": "Economy Single", "type": "Single", "price": 1599, "quantity": 10, "img": "economy.svg"},
    {"id": 13, "name": "City View Executive", "type": "Suite", "price": 7299, "quantity": 2, "img": "city.svg"},
    {"id": 14, "name": "Penthouse Suite", "type": "Luxury", "price": 11999, "quantity": 1, "img": "penthouse.svg"},
    {"id": 15, "name": "Terrace Garden Room", "type": "Family", "price": 5699, "quantity": 3, "img": "terrace.svg"}
]

bookings = []  # each booking: dict with id, room_id, room_name, customer, phone, days, total

# Helper to find room
def find_room(room_id):
    return next((r for r in rooms if r['id'] == room_id), None)

@app.route('/')
def index():
    search = request.args.get('search', '').strip().lower()
    filter_type = request.args.get('type', '').strip()
    sort = request.args.get('sort', '')
    filtered = rooms.copy()
    if search:
        filtered = [r for r in filtered if search in r['name'].lower() or search in r['type'].lower() or str(r['id'])==search]
    if filter_type:
        filtered = [r for r in filtered if r['type'] == filter_type]
    if sort == 'price_asc':
        filtered.sort(key=lambda x: x['price'])
    elif sort == 'price_desc':
        filtered.sort(key=lambda x: x['price'], reverse=True)
    types = sorted(list({r['type'] for r in rooms}))
    return render_template('index.html', rooms=filtered, types=types, hotel_name='Shah Hotel')

@app.route('/room/<int:room_id>')
def room_detail(room_id):
    room = find_room(room_id)
    if not room:
        flash('Room not found', 'danger')
        return redirect(url_for('index'))
    return render_template('room.html', room=room, hotel_name='Shah Hotel')

@app.route('/book/<int:room_id>', methods=['GET', 'POST'])
def book(room_id):
    room = find_room(room_id)
    if not room:
        flash('Room not found', 'danger')
        return redirect(url_for('index'))
    if request.method == 'POST':
        name = request.form.get('name','').strip()
        phone = request.form.get('phone','').strip()
        try:
            days = int(request.form.get('days',1))
        except:
            days = 1
        if not (name and phone):
            flash('Please enter name and phone', 'warning')
            return render_template('book.html', room=room)
        if room['quantity'] <= 0:
            flash('Sorry, no rooms available', 'danger')
            return redirect(url_for('index'))
        total = room['price'] * days
        booking_id = (bookings[-1]['id']+1) if bookings else 1
        booking = {"id": booking_id, "room_id": room['id'], "room_name": room['name'],
                   "customer": name, "phone": phone, "days": days, "total": total}
        bookings.append(booking)
        room['quantity'] -= 1
        return render_template('confirmation.html', booking=booking, hotel_name='Shah Hotel')
    return render_template('book.html', room=room, hotel_name='Shah Hotel')

@app.route('/bookings')
def show_bookings():
    total = sum(b['total'] for b in bookings)
    return render_template('bookings.html', bookings=bookings, total=total, hotel_name='Shah Hotel')

@app.route('/cancel/<int:booking_id>')
def cancel(booking_id):
    booking = next((b for b in bookings if b['id']==booking_id), None)
    if not booking:
        flash('Booking not found', 'warning')
    else:
        room = find_room(booking['room_id'])
        if room:
            room['quantity'] += 1
        bookings.remove(booking)
        flash('Booking canceled', 'info')
    return redirect(url_for('show_bookings'))

@app.route('/reset')
def reset():
    bookings.clear()
    # restore some default quantities (you can change as needed)
    for r in rooms:
        if r['id'] in (1,12):
            r['quantity'] = 8 if r['id']==1 else 10
        elif r['id'] in (2,8):
            r['quantity'] = 5
        elif r['id'] in (3,9,11,13):
            r['quantity'] = 2 if r['id'] in (9,11,13) else 3
        else:
            r['quantity'] = 3
    flash('Data reset', 'success')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
