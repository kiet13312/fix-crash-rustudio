from pathlib import Path
import ast
import json
import re

# Vietnamese translations for Rustudio's own interface. Roblox class names,
# Luau code, place names, user content and API identifiers stay untouched.
T = {
    "Explorer": "Khám phá",
    "Properties": "Thuộc tính",
    "Props": "Thuộc tính",
    "Output": "Đầu ra",
    "Output & Command Bar": "Đầu ra và thanh lệnh",
    "Toolbox": "Kho công cụ",
    "Terrain": "Địa hình",
    "Terrain Editor": "Trình chỉnh sửa địa hình",
    "Scripts": "Mã lệnh",
    "Script Editor": "Trình chỉnh sửa mã lệnh",
    "Anim": "Hoạt ảnh",
    "Animation Editor": "Trình chỉnh sửa hoạt ảnh",
    "Plugins": "Plugin",
    "Assets": "Tài nguyên",
    "Asset Manager": "Quản lý tài nguyên",
    "AI Assistant": "Trợ lý AI",
    "Rig Builder": "Tạo bộ khung nhân vật",
    "MicroProfiler": "Phân tích hiệu năng",
    "Controller Emulator": "Giả lập tay cầm",
    "Viewport": "Khung nhìn 3D",
    "Drafts": "Bản nháp",
    "Bytecode": "Mã byte",
    "Avatar Settings": "Cài đặt nhân vật",
    "File Sync": "Đồng bộ tệp",
    "Play Client": "Máy khách chơi",
    "Plugin": "Plugin",
    "None": "Không",
    "Transform": "Biến đổi",
    "Select": "Chọn",
    "Move": "Di chuyển",
    "Scale": "Tỷ lệ",
    "Rotate": "Xoay",
    "Lock": "Khóa",
    "AI": "AI",
    "Perf": "Hiệu năng",
    "Pad": "Điều khiển",
    "File": "Tệp",
    "Edit": "Chỉnh sửa",
    "View": "Xem",
    "Home": "Trang chủ",
    "Model": "Mô hình",
    "Test": "Kiểm thử",
    "Window": "Cửa sổ",
    "Help": "Trợ giúp",
    "Avatar": "Nhân vật",
    "Collaboration": "Cộng tác",
    "Debug": "Gỡ lỗi",
    "Part": "Khối",
    "Material": "Vật liệu",
    "Color": "Màu sắc",
    "Group": "Nhóm",
    "Anchor": "Neo",
    "Import": "Nhập",
    "Export": "Xuất",
    "Save": "Lưu",
    "Open": "Mở",
    "Cancel": "Hủy",
    "Close": "Đóng",
    "Delete": "Xóa",
    "Rename": "Đổi tên",
    "Refresh": "Làm mới",
    "Reset": "Đặt lại",
    "Apply": "Áp dụng",
    "Discard": "Loại bỏ",
    "Done": "Xong",
    "Search": "Tìm kiếm",
    "Name": "Tên",
    "Value": "Giá trị",
    "Position": "Vị trí",
    "Size": "Kích thước",
    "Opacity": "Độ mờ",
    "Visible": "Hiển thị",
    "Settings": "Cài đặt",
    "General": "Chung",
    "Advanced": "Nâng cao",
    "Basic": "Cơ bản",
    "Appearance": "Giao diện",
    "Performance": "Hiệu năng",
    "Graphics": "Đồ họa",
    "Quality": "Chất lượng",
    "Low": "Thấp",
    "Medium": "Trung bình",
    "High": "Cao",
    "Automatic": "Tự động",
    "Custom": "Tùy chỉnh",
    "Server": "Máy chủ",
    "Client": "Máy khách",
    "Players": "Người chơi",
    "Inventory": "Kho đồ",
    "Recent": "Gần đây",
    "Creations": "Nội dung đã tạo",
    "Groups": "Nhóm",
    "Templates": "Mẫu",
    "Saving to Roblox…": "Đang lưu lên Roblox…",
    "Save changes before joining Team Create?": "Lưu thay đổi trước khi tham gia Team Create?",
    "Discard unsaved changes?": "Loại bỏ các thay đổi chưa lưu?",
    "Starting Play…": "Đang khởi chạy chế độ chơi…",
    "Save As…": "Lưu thành…",
    "Pop Out": "Tách thành cửa sổ",
    "Float in Window": "Mở trong cửa sổ nổi",
    "Dock Back": "Gắn lại vào bảng",
    "Keep this Client at full quality & frame rate even when unfocused": "Giữ chất lượng đồ họa và tốc độ khung hình tối đa cho máy khách này khi không được chọn",
    "Open project": "Mở dự án",
    "Customize Movement Gizmos": "Tùy chỉnh nút điều khiển di chuyển",
    "Drag box or any green edge/corner": "Kéo khung hoặc cạnh/góc màu xanh",
    "Swap Sides": "Đổi bên",
    "Altitude Pad": "Bảng điều khiển độ cao",
    "Drag box or any green edge/corner": "Kéo khung hoặc cạnh/góc màu xanh",
    "Position": "Vị trí",
    "Opacity": "Độ mờ",
    "Zone": "Vùng",
    "Controller Emulator": "Giả lập tay cầm",
    "Move Increment": "Bước di chuyển",
    "Rotate Increment": "Bước xoay",
    "Insert Part": "Chèn khối",
    "Box Select: drag to select": "Chọn vùng: kéo để chọn",
    "Comments…": "Bình luận…",
    "Save to Roblox…": "Lưu lên Roblox…",
    "Solid Modeling": "Mô hình hóa khối",
    "Insert Here": "Chèn tại đây",
    "Alpha": "Độ trong suốt",
    "Edit Menu:": "Chỉnh sửa menu:",
    "Dropdown:": "Menu thả xuống:",
    "Icon:": "Biểu tượng:",
    "Dropdown Items:": "Các mục trong menu:",
    "Tap to Add Action:": "Chạm để thêm thao tác:",
    "Current Items (reorder or remove):": "Mục hiện tại (có thể sắp xếp hoặc xóa):",
    "Add Action:": "Thêm thao tác:",
    "Starter Layout Presets": "Bố cục có sẵn",
    "Export & Safe Import Layout": "Xuất và nhập bố cục an toàn",
    "Export & Share": "Xuất và chia sẻ",
    "Import Someone's Layout (Safe, Pure Data)": "Nhập bố cục của người khác (an toàn, chỉ gồm dữ liệu)",
    "Imports only validated UI actions & positions — zero scripts or code.": "Chỉ nhập thao tác và vị trí giao diện đã được xác thực — không nhập script hay mã lệnh.",
    "Apply Imported Layout": "Áp dụng bố cục đã nhập",
    "Manage…": "Quản lý…",
    "Plugin tool active": "Đang dùng công cụ plugin",
    "OPEN PLUGIN PANELS": "MỞ BẢNG PLUGIN",
    "Open Plugin Management": "Mở quản lý plugin",
    "Import Local Plugin…": "Nhập plugin từ thiết bị…",
    "+ New": "+ Tạo mới",
    "Tag": "Thẻ",
    "Session ID:": "ID phiên:",
    "Copy ID": "Sao chép ID",
    "Copy Logs": "Sao chép nhật ký",
    "Send Snapshot": "Gửi ảnh chụp trạng thái",
    "Insert Object": "Chèn đối tượng",
    "+ Add Client": "+ Thêm máy khách",
    "Fit": "Vừa khung",
    "Reset Zone": "Đặt lại vùng",
    "Empty dropdown — edit in Customize UI.": "Menu đang trống — hãy chỉnh sửa trong Tùy chỉnh giao diện.",
    "Edit Items": "Chỉnh sửa mục",
    "< Back to Bar": "← Quay lại thanh công cụ",
    "Edit": "Chỉnh sửa",
    "--- Separator ---": "— Dấu phân cách —",
    "+ New Dropdown": "+ Menu thả xuống mới",
    "+ Separator": "+ Dấu phân cách",
    "Copy Share Code": "Sao chép mã chia sẻ",
    "Share…": "Chia sẻ…",
    "Save JSON": "Lưu JSON",
    "Paste Clipboard": "Dán từ bộ nhớ tạm",
    "Preview Import": "Xem trước nội dung nhập",
    "Revert Previous": "Khôi phục thao tác trước",
    "Run": "Chạy",
    "Deactivate": "Tắt",
    "Toolbox": "Kho công cụ",
    "Creator Store": "Cửa hàng Creator",
    "Snap zone tightly around control": "Thu vùng bám sát nút điều khiển",
    "Playhead / Duration (tap to change duration)": "Vị trí phát / Thời lượng (chạm để đổi thời lượng)",
    "Cycle Grid Snap Size": "Đổi kích thước bước lưới",
    "Paste RSTUI1:... share code or JSON here": "Dán mã chia sẻ RSTUI1:... hoặc JSON vào đây",
    "Run Luau command…": "Chạy lệnh Luau…",
    "Search scripts or path…": "Tìm script hoặc đường dẫn…",
    "optional username": "tên người dùng (không bắt buộc)",
    "JUMP TO": "ĐI TỚI",
    "Opening…": "Đang mở…",
    "Places you open from Roblox show up here.": "Các địa điểm bạn mở từ Roblox sẽ xuất hiện tại đây.",
    "Open a Template": "Mở mẫu",
    "Drop a .rbxl or .rbxlx file to add it as a template": "Thả tệp .rbxl hoặc .rbxlx vào đây để thêm làm mẫu",
    "See what's possible on Roblox in popular genres with our ready-made experiences, or start from scratch.": "Khám phá các thể loại phổ biến trên Roblox bằng những trải nghiệm mẫu, hoặc bắt đầu từ đầu.",
    "No Templates to display.": "Không có mẫu để hiển thị.",
    "Files and folders you open show up here.": "Các tệp và thư mục bạn mở sẽ xuất hiện tại đây.",
    "Loading…": "Đang tải…",
    "Checking Roblox session…": "Đang kiểm tra phiên Roblox…",
    "Sign in…": "Đăng nhập…",
    "Open by place ID or URL:": "Mở bằng ID địa điểm hoặc URL:",
    "Open start place": "Mở địa điểm bắt đầu",
    "Open a local copy": "Mở bản sao trên thiết bị",
    "Copy place ID": "Sao chép ID địa điểm",
    "Remove from Recent": "Xóa khỏi danh sách gần đây",
    "Set thumbnail…": "Đặt ảnh thu nhỏ…",
    "Replace place file…": "Thay tệp địa điểm…",
    "Copy original path": "Sao chép đường dẫn gốc",
    "Copy path": "Sao chép đường dẫn",
    "Copy start place ID": "Sao chép ID địa điểm bắt đầu",
    "Copy universe ID": "Sao chép ID universe",
    "Roblox account": "Tài khoản Roblox",
    "🔍 Search": "🔍 Tìm kiếm",
    "A *.project.json folder (files are the truth)": "Thư mục *.project.json (các tệp là dữ liệu gốc)",
    "Dismiss": "Bỏ qua",
    "Add a place file (.rbxl / .rbxlx) as a template, or drop one on the page": "Thêm tệp địa điểm (.rbxl / .rbxlx) làm mẫu hoặc thả tệp vào trang này",
    "Hide this template (Reset brings it back)": "Ẩn mẫu này (Đặt lại để hiện lại)",
    "Checking with Roblox…": "Đang kiểm tra với Roblox…",
    "Not signed in": "Chưa đăng nhập",
    "Sign-in unavailable": "Không thể đăng nhập",
    "Sign-in is not available here": "Không hỗ trợ đăng nhập tại đây",
    "Sign in to open your places": "Đăng nhập để mở địa điểm của bạn",
    "Add account": "Thêm tài khoản",
    "Paste .ROBLOSECURITY cookie": "Dán cookie .ROBLOSECURITY",
    "Paste": "Dán",
    "From a browser signed in to roblox.com": "Lấy từ trình duyệt đã đăng nhập roblox.com",
    "Enter this code on Roblox": "Nhập mã này trên Roblox",
    "Copy code": "Sao chép mã",
    "Open Roblox ↗": "Mở Roblox ↗",
    "Open the page again": "Mở lại trang",
    "Sign in with your browser": "Đăng nhập bằng trình duyệt",
    "Remove": "Xóa",
    "Remove from this computer": "Xóa khỏi thiết bị này",
    "Enter this code on roblox.com": "Nhập mã này trên roblox.com",
    "Copy Code": "Sao chép mã",
    "Quick 6-digit code in your browser — no password typed in Rustudio.": "Dùng mã gồm 6 chữ số trong trình duyệt — không cần nhập mật khẩu vào Rustudio.",
    "Sign in": "Đăng nhập",
    "Paste .ROBLOSECURITY": "Dán .ROBLOSECURITY",
    "Skip": "Bỏ qua",
    "GRAPHICS PRESET": "CHẾ ĐỘ ĐỒ HỌA",
    "Command History": "Lịch sử lệnh",
    "No commands run yet.": "Chưa có lệnh nào được chạy.",
    "Saved Commands": "Lệnh đã lưu",
    "No saved commands yet. Type a command and click + Save Current.": "Chưa có lệnh đã lưu. Nhập lệnh rồi nhấn + Lưu hiện tại.",
    "Clear": "Xóa",
    "Filter history...": "Lọc lịch sử...",
    "Run command": "Chạy lệnh",
    "Delete saved command": "Xóa lệnh đã lưu",
    "Command History (Ctrl+Up/Down)": "Lịch sử lệnh (Ctrl+Mũi tên lên/xuống)",
    "Run command (Ctrl+Enter)": "Chạy lệnh (Ctrl+Enter)",
    "Copy Diagnostic Log Path": "Sao chép đường dẫn nhật ký chẩn đoán",
    "Output Settings": "Cài đặt đầu ra",
    "Clear Output": "Xóa nội dung đầu ra",
    "Filter...": "Lọc...",
    "Reset Settings": "Đặt lại cài đặt",
    "Tweak colors live, or browse and manage theme addons": "Điều chỉnh màu trực tiếp hoặc duyệt và quản lý tiện ích giao diện",
    "Tag / Username:": "Thẻ / Tên người dùng:",
    "(enable Debug logging above)": "(bật nhật ký gỡ lỗi ở phía trên)",
    "Preview, copy, save, or send a scrubbed report": "Xem trước, sao chép, lưu hoặc gửi báo cáo đã loại bỏ dữ liệu nhạy cảm",
    "Send Snapshot / Flush": "Gửi ảnh chụp / Xóa bộ đệm",
    "Reset every Studio setting to its default?": "Đặt lại tất cả cài đặt Studio về mặc định?",
    "Reset All Settings": "Đặt lại tất cả cài đặt",
    "Quality preset": "Mức chất lượng",
    "Customize Theme…": "Tùy chỉnh giao diện…",
    "Manage Addons…": "Quản lý tiện ích…",
    "Copy Debug Logs": "Sao chép nhật ký gỡ lỗi",
    "Open Debug Report…": "Mở báo cáo gỡ lỗi…",
    "Send Debug Report…": "Gửi báo cáo gỡ lỗi…",
    "FPS (empty: Unlimited)": "FPS (để trống: không giới hạn)",
    "Studio Settings": "Cài đặt Studio",
    "Saving…": "Đang lưu…",
    "This place must be saved to Roblox to configure cloud experience settings.": "Cần lưu địa điểm này lên Roblox để cấu hình cài đặt trải nghiệm trực tuyến.",
    "Save to Roblox": "Lưu lên Roblox",
    "Loading experience settings from Roblox…": "Đang tải cài đặt trải nghiệm từ Roblox…",
    "Failed to load experience settings": "Không thể tải cài đặt trải nghiệm",
    "Name cannot be empty.": "Tên không được để trống.",
    "Name is too long.": "Tên quá dài.",
    "Name was moderated by Roblox.": "Tên đã bị Roblox kiểm duyệt.",
    "Description is too long.": "Mô tả quá dài.",
    "Description was moderated by Roblox.": "Mô tả đã bị Roblox kiểm duyệt.",
    "Square 512×512 PNG or JPEG recommended.": "Khuyến nghị ảnh PNG hoặc JPEG vuông 512×512.",
    "Using default placeholder icon.": "Đang dùng biểu tượng mặc định.",
    "Remove": "Xóa",
    "Not set": "Chưa đặt",
    "Content Maturity:": "Mức độ nội dung:",
    "Select the devices that players can use to join this experience.": "Chọn thiết bị mà người chơi có thể dùng để tham gia trải nghiệm này.",
    "At least one playable device must be selected.": "Phải chọn ít nhất một thiết bị có thể chơi.",
    "Enable Collaborative Editing (Script Drafts)": "Bật chỉnh sửa cộng tác (bản nháp mã lệnh)",
    "When enabled, script edits stay as private drafts until committed. Turn off for real-time Live Scripting (Roblox Studio default).": "Khi bật, thay đổi mã lệnh sẽ nằm trong bản nháp riêng cho đến khi được áp dụng. Tắt để dùng chỉnh sửa trực tiếp theo thời gian thực (mặc định của Roblox Studio).",
    "Open Collaborate…": "Mở Cộng tác…",
    "Communication features must comply with:": "Các tính năng giao tiếp phải tuân thủ:",
    "You are responsible for assets inserted in your experience complying with Roblox Terms of Use.": "Bạn chịu trách nhiệm bảo đảm tài nguyên chèn vào trải nghiệm tuân thủ Điều khoản sử dụng của Roblox.",
    "Requires 13+ ID verification.": "Yêu cầu xác minh danh tính từ 13 tuổi trở lên.",
    "You must be 13+ ID verified to access this API.": "Bạn phải xác minh danh tính từ 13 tuổi trở lên để dùng API này.",
    "No local secrets configured. Click": "Chưa cấu hình bí mật cục bộ. Nhấn",
    "Name": "Tên",
    "Value": "Giá trị",
    "Domain": "Miền",
    "Actions": "Thao tác",
    "You are editing a draft. Your changes won't be saved until you click Apply, then Save.": "Bạn đang chỉnh sửa bản nháp. Thay đổi sẽ chưa được lưu cho đến khi nhấn Áp dụng rồi Lưu.",
    "Leave empty to keep the current value. Enter": "Để trống nếu muốn giữ giá trị hiện tại. Nhập",
    "Enter a valid Robux price between 25 and 1,000.": "Nhập giá Robux hợp lệ từ 25 đến 1.000.",
    "Free private servers.": "Máy chủ riêng miễn phí.",
    "Price must be 0 (Free) or at least 10 Robux.": "Giá phải bằng 0 (miễn phí) hoặc ít nhất 10 Robux.",
    "Enter a valid number (0 for Free, or ≥ 10).": "Nhập số hợp lệ (0 để miễn phí hoặc ≥ 10).",
    "This experience does not currently meet Roblox's rewarded ads eligibility criteria.": "Trải nghiệm này hiện chưa đáp ứng tiêu chí tham gia quảng cáo có thưởng của Roblox.",
    "No developer products yet.": "Chưa có sản phẩm dành cho nhà phát triển.",
    "Price": "Giá",
    "Action": "Thao tác",
    "Save Product": "Lưu sản phẩm",
    "No badges found for this experience.": "Không tìm thấy huy hiệu nào cho trải nghiệm này.",
    "Status": "Trạng thái",
    "Discard Changes?": "Loại bỏ thay đổi?",
    "Upload Image…": "Tải ảnh lên…",
    "↑ Up": "↑ Lên",
    "↓ Down": "↓ Xuống",
    "+ Add Screenshot…": "+ Thêm ảnh chụp màn hình…",
    "+ Add Secret": "+ Thêm bí mật",
    "← Back": "← Quay lại",
    "+ Create Developer Product": "+ Tạo sản phẩm dành cho nhà phát triển",
    "Retry": "Thử lại",
    "Revert": "Khôi phục",
    "Manage Genre ↗": "Quản lý thể loại ↗",
    "Maturity Questionnaire ↗": "Bảng câu hỏi mức độ nội dung ↗",
    "Edit": "Chỉnh sửa",
    "Discard Draft": "Hủy bản nháp",
    "Price (Robux):": "Giá (Robux):",
    "Monthly Price (Robux):": "Giá hàng tháng (Robux):",
    "Name:": "Tên:",
    "Price (R$):": "Giá (R$):",
    "Description:": "Mô tả:",
    "You have unsaved Experience Settings changes. Would you like to discard all changes?": "Bạn có thay đổi cài đặt trải nghiệm chưa lưu. Bạn có muốn loại bỏ tất cả thay đổi không?",
    "Keep Editing": "Tiếp tục chỉnh sửa",
    "Dismiss": "Bỏ qua",
    "Reload settings from Roblox": "Tải lại cài đặt từ Roblox",
    "Experience name": "Tên trải nghiệm",
    "Describe your experience…": "Mô tả trải nghiệm của bạn…",
    "Alt text (accessibility description)": "Văn bản thay thế (mô tả trợ năng)",
    "Enter secret value": "Nhập giá trị bí mật",
    "Experience Settings": "Cài đặt trải nghiệm",
    "Import 3D…": "Nhập mô hình 3D…",
    "Import Roblox Model…": "Nhập mô hình Roblox…",
    "Custom tabs: not in rustudio yet": "Tab tùy chỉnh: Rustudio chưa hỗ trợ",
    "Where new Client views open by default": "Vị trí mặc định để mở cửa sổ máy khách mới",
    "Pause: not in rustudio yet": "Tạm dừng: Rustudio chưa hỗ trợ",
    "Focus Server view & inspect Server DataModel": "Tập trung vào chế độ xem máy chủ và kiểm tra DataModel của máy chủ",
    "Start new sessions and newly added Clients in Full Quality": "Khởi chạy phiên mới và máy khách vừa thêm ở chất lượng tối đa",
    "Device Simulator": "Trình giả lập thiết bị",
    "Toggle Touch / Mobile Studio UI": "Bật/tắt giao diện cảm ứng / Studio di động",
    "Notifications: not in rustudio yet": "Thông báo: Rustudio chưa hỗ trợ",
    "Share: not in rustudio yet": "Chia sẻ: Rustudio chưa hỗ trợ",
    "Dragger settings: movement mode, collisions, joins and snapping": "Cài đặt công cụ kéo: chế độ di chuyển, va chạm, liên kết và căn chỉnh",
    "Physical drags and handle moves / scales stop where parts would overlap": "Kéo và thay đổi kích thước sẽ dừng trước khi các khối chồng lấn",
    "Dropped parts are welded to the parts they touch": "Các khối được thả sẽ hàn vào khối mà chúng tiếp xúc",
    "Drop onto the bounding box of the part under the mouse instead of its shape": "Thả vào hộp bao của khối bên dưới con trỏ thay vì bề mặt hình dạng",
    "Snap the dragged selection's edges and centre to the target's (Shift+C)": "Căn cạnh và tâm vùng chọn đang kéo theo mục tiêu (Shift+C)",
    "Align Move, Scale, and Rotate gizmo handles to the selection's local axes": "Căn tay nắm di chuyển, tỷ lệ và xoay theo trục cục bộ của vùng chọn",
    "Place Move arrows outside the selection's bounding box instead of at its center": "Đặt mũi tên di chuyển bên ngoài hộp bao của vùng chọn thay vì ở giữa",
    "Show live distance, angle, and GUI size/position readouts while dragging gizmos": "Hiển thị trực tiếp khoảng cách, góc và kích thước/vị trí GUI khi kéo tay nắm",
    "Snap moves to the grid": "Căn di chuyển theo lưới",
    "Snap rotation": "Căn góc xoay",
    "Test Here": "Kiểm thử tại đây",
    "Run": "Chạy",
    "Server & Clients": "Máy chủ và máy khách",
    "Show diff first": "Xem khác biệt trước",
    "Files win": "Ưu tiên tệp",
    "Place wins": "Ưu tiên địa điểm",
    "Blank": "Trống",
    "Gameplay": "Lối chơi",
    "Obby": "Vượt chướng ngại vật",
    "Racing": "Đua xe",
    "Roleplay": "Nhập vai",
    "Tycoon": "Mô phỏng kinh doanh",
    "Dark": "Tối",
    "Light": "Sáng",
    "Modern": "Hiện đại",
    "Classic": "Cổ điển",
    "Timeline": "Dòng thời gian",
    "Table": "Bảng",
    "Counters": "Bộ đếm",
    "GPU": "GPU",
    "Permissions": "Quyền",
    "Connect": "Kết nối",
    "Activity": "Hoạt động",
    "Global": "Toàn cục",
    "Workspace": "Không gian làm việc",
    "Block Rig": "Bộ khung khối",
    "Preset": "Thiết lập sẵn",
    "Read the place": "Đọc địa điểm",
    "Edit the place": "Chỉnh sửa địa điểm",
    "Show diff first": "Xem khác biệt trước",
    "IK Mode:": "Chế độ IK:",
    "Search:": "Tìm kiếm:",
    "Platform": "Nền tảng",
    "Generic Gamepad": "Tay cầm chơi game phổ thông",
    "Command Bar": "Thanh lệnh",
    "Filter Properties ({})": "Lọc thuộc tính ({})",
    "Place {}": "Địa điểm {}",
    "STEP {} OF {}": "BƯỚC {} / {}",
    "Camera {:.1}, {:.1}, {:.1}": "Camera {:.1}, {:.1}, {:.1}",
    "{} selected": "Đã chọn {}",
    "{} parts": "{} khối",
    "Snap off": "Tắt căn chỉnh",
    "Snap {} st / {}°": "Bước căn chỉnh {} stud / {}°",
    " fps": " FPS",
}

def rust_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)

def decode_literal(literal: str) -> str:
    try:
        return ast.literal_eval(literal)
    except Exception:
        return literal[1:-1]

def translate_widget_literals(source: str) -> tuple[str, int]:
    total = 0

    def sub(pattern: str, text: str) -> str:
        nonlocal total
        rx = re.compile(pattern, re.S)

        def repl(m: re.Match) -> str:
            nonlocal total
            value = decode_literal(m.group("literal"))
            translated = T.get(value)
            if translated is None or translated == value:
                return m.group(0)
            total += 1
            return m.group("prefix") + rust_string(translated)

        return rx.sub(repl, text)

    # Static strings passed directly to egui text/widgets and their tooltips.
    patterns = [
        r'(?P<prefix>(?:(?:egui::)?(?:RichText|Button|Label|Window|CollapsingHeader|MenuButton)::new|(?:egui::)?ComboBox::from_label)\s*\(\s*)(?P<literal>"(?:\\.|[^"\\])*")',
        r'(?P<prefix>\bui\.(?:label|button|small_button|heading|strong|weak|monospace|link|menu_button|collapsing)\s*\(\s*)(?P<literal>"(?:\\.|[^"\\])*")',
        r'(?P<prefix>\.(?:hint_text|on_hover_text|on_disabled_hover_text|tooltip_text)\s*\(\s*)(?P<literal>"(?:\\.|[^"\\])*")',
        r'(?P<prefix>\bui\.(?:checkbox|selectable_label)\s*\([^,\n]*,\s*)(?P<literal>"(?:\\.|[^"\\])*")',
        r'(?P<prefix>\bui\.(?:radio_value|selectable_value)\s*\([^,\n]*,\s*[^,\n]*,\s*)(?P<literal>"(?:\\.|[^"\\])*")',
        # Formatting strings that become visible through a label or button.
        r'(?P<prefix>\bformat!\s*\(\s*)(?P<literal>"(?:\\.|[^"\\])*")',
    ]
    for pattern in patterns:
        source = sub(pattern, source)

    return source, total

# Add the runtime translation for enum labels that are returned through
# MobileDrawer::label/title and Tool/Tab label/title methods.
keys = [
    "Explorer", "Properties", "Props", "Output", "Output & Command Bar", "Toolbox",
    "Terrain", "Terrain Editor", "Scripts", "Script Editor", "Anim", "Animation Editor",
    "Plugins", "Assets", "Asset Manager", "AI Assistant", "Rig Builder", "MicroProfiler",
    "Controller Emulator", "Viewport", "Drafts", "Bytecode", "Avatar Settings", "File Sync",
    "Play Client", "Plugin", "None", "Transform", "Select", "Move", "Scale", "Rotate", "Lock",
    "AI", "Perf", "Pad",
]
arms = "\n".join(f"        {rust_string(k)} => {rust_string(T[k])}," for k in keys)
locale_source = f'''//! Vietnamese UI strings for the Android Vietnamese flavor.
pub fn tr(source: &'static str) -> &'static str {{
    if option_env!("RUSTUDIO_LOCALE") != Some("vi") {{ return source; }}
    match source {{
{arms}
        _ => source,
    }}
}}
'''
Path("src/locale.rs").write_text(locale_source)

lib = Path("src/lib.rs")
lib_text = lib.read_text()
if "pub mod locale;" not in lib_text:
    anchor = "pub mod mobile_ui;\n"
    if lib_text.count(anchor) != 1:
        raise SystemExit("Could not safely register the Vietnamese locale module.")
    lib.write_text(lib_text.replace(anchor, anchor + "pub mod locale;\n", 1))

def translate_label_methods(source: str) -> tuple[str, int]:
    """Translate static enum labels returned by label()/title() helpers."""
    count = 0
    head_rx = re.compile(
        r'(?m)^(?P<line>[ 	]*)(?:(?:pub(?:\([^)]*\))?)\s+)?(?:const\s+)?fn\s+'
        r'(?:label|title|display_name|description|hint|tooltip|summary)\s*'
        r'\([^)]*\)\s*->\s*&\x27static str\s*\{'
    )
    out = source
    offset = 0
    for match in list(head_rx.finditer(source)):
        indent = len(match.group("line"))
        tail = source[match.end():]
        close_rx = re.compile(r'(?m)^[ \t]{' + str(indent) + r'}\}[ \t]*# mobile controls, ribbon, start page, dialogs, settings, editor panels,
# script tools, output, terrain and built-in editor panels.
roots = [Path("src")]
profiler_ui = Path("crates/rustudio-profiler-ui/src")
if profiler_ui.exists():
    roots.append(profiler_ui)

changed_files = 0
translated_total = 0
for root in roots:
    for path in sorted(root.rglob("*.rs")):
        if "selftest" in path.parts:
            continue
        original = path.read_text(encoding="utf-8")
        updated = original
        enum_count = 0
        if path not in (Path("src/mobile_ui.rs"), Path("src/app.rs")):
            updated, enum_count = translate_label_methods(updated)
        updated, widget_count = translate_widget_literals(updated)
        count = enum_count + widget_count
        if updated != original:
            path.write_text(updated, encoding="utf-8")
            changed_files += 1
            translated_total += count

# Keep the small enum-label translation hooks used by the drawer and dock.
p = Path("src/mobile_ui.rs")
s = p.read_text(encoding="utf-8")
for source in ["Explorer","Props","Output","Toolbox","Terrain","Scripts","Anim","Plugins","Assets","AI","Rigs","Perf","Pad",
               "Properties","Output & Command Bar","Terrain Editor","Script Editor","Animation Editor","Asset Manager",
               "AI Assistant","Rig Builder","MicroProfiler","Controller Emulator"]:
    s = s.replace(f'=> "{source}",', f'=> crate::locale::tr("{source}"),')
p.write_text(s, encoding="utf-8")

p = Path("src/app.rs")
s = p.read_text(encoding="utf-8")
for source in ["None","Transform","Select","Move","Scale","Rotate","Lock","Viewport","Explorer","Properties","Output",
               "Drafts","Bytecode","Avatar Settings","Terrain Editor","Toolbox","Asset Manager","File Sync",
               "AI Assistant","Controller Emulator","MicroProfiler","Script","Play Client","Plugin"]:
    s = s.replace(f'=> "{source}",', f'=> crate::locale::tr("{source}"),')
p.write_text(s, encoding="utf-8")

# Change Android identity only for Vietnamese builds.
manifest = Path("tools/android/AndroidManifest.xml")
m = manifest.read_text(encoding="utf-8")
if 'package="io.github.rippelz.rustudio"' not in m:
    raise SystemExit("Android package declaration changed; review flavor identity patch")
if __import__("os").environ.get("RUSTUDIO_LOCALE") == "vi":
    m = m.replace('package="io.github.rippelz.rustudio"', 'package="io.github.rippelz.rustudio.vi"', 1)
    m = m.replace('android:label="Rustudio"', 'android:label="Rustudio Việt hóa"')
manifest.write_text(m, encoding="utf-8")

if translated_total < 80:
    raise SystemExit(f"Localization coverage check failed: only {translated_total} UI strings translated.")
print(f"Vietnamese UI patch: translated {translated_total} visible strings in {changed_files} Rust source files.")
print("English builds skip this patch and retain the official upstream UI.")
)
        close = close_rx.search(tail)
        if close is None:
            continue
        body_start = match.end()
        body_end = body_start + close.start()
        body = out[body_start + offset:body_end + offset]
        arm_rx = re.compile(r'(?P<prefix>=>\s*)(?P<literal>"(?:\\.|[^"\\])*")(?P<suffix>\s*,)')
        def arm_replace(m: re.Match) -> str:
            nonlocal count
            value = decode_literal(m.group("literal"))
            translated = T.get(value)
            if translated is None or translated == value:
                return m.group(0)
            count += 1
            return m.group("prefix") + "crate::locale::tr(" + m.group("literal") + ")" + m.group("suffix")
        new_body = arm_rx.sub(arm_replace, body)
        out = out[:body_start + offset] + new_body + out[body_end + offset:]
        offset += len(new_body) - len(body)
    return out, count

# Apply text replacements across the actual app UI source tree. This includes
# mobile controls, ribbon, start page, dialogs, settings, editor panels,
# script tools, output, terrain and built-in editor panels.
roots = [Path("src")]
profiler_ui = Path("crates/rustudio-profiler-ui/src")
if profiler_ui.exists():
    roots.append(profiler_ui)

changed_files = 0
translated_total = 0
for root in roots:
    for path in sorted(root.rglob("*.rs")):
        if "selftest" in path.parts:
            continue
        original = path.read_text(encoding="utf-8")
        updated, count = translate_widget_literals(original)
        if updated != original:
            path.write_text(updated, encoding="utf-8")
            changed_files += 1
            translated_total += count

# Keep the small enum-label translation hooks used by the drawer and dock.
p = Path("src/mobile_ui.rs")
s = p.read_text(encoding="utf-8")
for source in ["Explorer","Props","Output","Toolbox","Terrain","Scripts","Anim","Plugins","Assets","AI","Rigs","Perf","Pad",
               "Properties","Output & Command Bar","Terrain Editor","Script Editor","Animation Editor","Asset Manager",
               "AI Assistant","Rig Builder","MicroProfiler","Controller Emulator"]:
    s = s.replace(f'=> "{source}",', f'=> crate::locale::tr("{source}"),')
p.write_text(s, encoding="utf-8")

p = Path("src/app.rs")
s = p.read_text(encoding="utf-8")
for source in ["None","Transform","Select","Move","Scale","Rotate","Lock","Viewport","Explorer","Properties","Output",
               "Drafts","Bytecode","Avatar Settings","Terrain Editor","Toolbox","Asset Manager","File Sync",
               "AI Assistant","Controller Emulator","MicroProfiler","Script","Play Client","Plugin"]:
    s = s.replace(f'=> "{source}",', f'=> crate::locale::tr("{source}"),')
p.write_text(s, encoding="utf-8")

# Change Android identity only for Vietnamese builds.
manifest = Path("tools/android/AndroidManifest.xml")
m = manifest.read_text(encoding="utf-8")
if 'package="io.github.rippelz.rustudio"' not in m:
    raise SystemExit("Android package declaration changed; review flavor identity patch")
if __import__("os").environ.get("RUSTUDIO_LOCALE") == "vi":
    m = m.replace('package="io.github.rippelz.rustudio"', 'package="io.github.rippelz.rustudio.vi"', 1)
    m = m.replace('android:label="Rustudio"', 'android:label="Rustudio Việt hóa"')
manifest.write_text(m, encoding="utf-8")

if translated_total < 80:
    raise SystemExit(f"Localization coverage check failed: only {translated_total} UI strings translated.")
print(f"Vietnamese UI patch: translated {translated_total} visible strings in {changed_files} Rust source files.")
print("English builds skip this patch and retain the official upstream UI.")
