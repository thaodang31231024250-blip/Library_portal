# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request

class LibraryPortal(http.Controller):

    # --- PHẦN 2: HTTP CONTROLLER ---

    @http.route('/library/books', type='http', auth='public', website=True)
    def list_books(self, **kwargs):
        # Lấy danh sách sách đang có sẵn
        books = request.env['library.book'].sudo().search([('state', '=', 'available')])
        return request.render('library_portal.book_list_template', {
            'books': books
        })

    @http.route('/library/book/<model("library.book"):book>', type='http', auth='public', website=True)
    def book_detail(self, book, **kwargs):
        # Odoo tự trả về 404 nếu book không tồn tại nhờ model converter
        return request.render('library_portal.book_detail_template', {
            'book': book
        })

    @http.route('/library/borrow/<model("library.book"):book>', type='http', auth='public', website=True, methods=['GET'])
    def borrow_form(self, book, **kwargs):
        return request.render('library_portal.borrow_form_template', {
            'book': book,
            'errors': {},
            'values': {}
        })

    @http.route('/library/borrow/submit', type='http', auth='public', methods=['POST'], website=True, csrf=True)
    def borrow_submit(self, **post):
        name = post.get('name')
        email = post.get('email')
        phone = post.get('phone')
        book_id = int(post.get('book_id')) if post.get('book_id') else False
        
        # Validate dữ liệu theo yêu cầu [cite: 51]
        errors = {}
        if not name:
            errors['name'] = 'Tên không được để trống'
        if not email or '@' not in email:
            errors['email'] = 'Email phải chứa ký tự @'

        if errors:
            book = request.env['library.book'].sudo().browse(book_id)
            return request.render('library_portal.borrow_form_template', {
                'book': book,
                'errors': errors,
                'values': post
            })

        # Tạo bản ghi [cite: 53]
        borrow_request = request.env['library.borrow.request'].sudo().create({
            'name': name,
            'email': email,
            'phone': phone,
            'book_id': book_id,
        })

        return request.redirect('/library/borrow/thank-you?id=%s' % borrow_request.id)

    @http.route('/library/borrow/thank-you', type='http', auth='public', website=True)
    def borrow_thanks(self, **kwargs):
        return "<h1>Cảm ơn bạn đã đăng ký mượn sách! Mã yêu cầu: %s</h1>" % kwargs.get('id')

    # --- PHẦN 3: JSON API ---

    @http.route('/api/library/books', type='json', auth='public', methods=['POST'])
    def api_get_books(self, **kwargs):
        """API lấy danh sách sách [cite: 56]"""
        books = request.env['library.book'].sudo().search([('state', '=', 'available')])
        return [{
            'id': b.id,
            'name': b.name,
            'author': b.author,
            'quantity': b.quantity
        } for b in books]

    @http.route('/api/library/borrow', type='json', auth='public', methods=['POST'])
    def api_create_borrow(self, **kwargs):
        """API tạo yêu cầu mượn [cite: 61, 62]"""
        book_id = kwargs.get('book_id')
        book = request.env['library.book'].sudo().browse(book_id)
        
        # Validate book_id và quantity [cite: 66]
        if not book.exists() or book.quantity <= 0:
            return {"success": False, "error": "Sách không tồn tại hoặc đã hết hàng"}

        new_req = request.env['library.borrow.request'].sudo().create({
            'name': kwargs.get('name'),
            'email': kwargs.get('email'),
            'phone': kwargs.get('phone'),
            'book_id': book.id,
        })
        return {"success": True, "request_id": new_req.id}

    @http.route('/api/library/my-requests', type='json', auth='user', methods=['POST'])
    def api_my_requests(self, **kwargs):
        """API lịch sử mượn của user hiện tại [cite: 70, 71, 73]"""
        user_email = request.env.user.partner_id.email
        reqs = request.env['library.borrow.request'].sudo().search([('email', '=', user_email)])
        return [{
            'id': r.id,
            'book_name': r.book_id.name,
            'state': r.state
        } for r in reqs]