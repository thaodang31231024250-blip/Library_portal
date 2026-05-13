{
    'name': 'Library Portal',
    'version': '1.0',
    'category': 'Services/Library',
    'summary': 'Quản lý sách và đăng ký mượn sách qua Website',
    'description': """
        Module cho phép:
        - Quản lý danh sách sách trong thư viện.
        - Hiển thị sách và form mượn sách trên Website.
        - Cung cấp API JSON cho ứng dụng mobile.
    """,
    'author': 'Đặng Lý Phương Thảo',
    'depends': [
        'base',
        'website',  
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/library_views.xml',
        'views/templates.xml',
    ], # Đã xóa dấu ] thừa và dấu phẩy lỗi ở đây
    'installable': True,
    'application': True,
    'license': 'LGPL-3',   
}