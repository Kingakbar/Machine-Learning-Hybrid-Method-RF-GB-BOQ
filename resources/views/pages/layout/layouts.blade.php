<!DOCTYPE html>
<html lang="id">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dashboard Konstruksi RAB</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css">
    @vite(['resources/css/app.css', 'resources/js/app.js'])
    <link rel="stylesheet" href="https://cdn.datatables.net/1.13.6/css/dataTables.bootstrap5.min.css">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/animate.css/4.1.1/animate.min.css" />
    <link rel="shortcut icon" href="{{ asset('asset/img/logo.png') }}" type="image/x-icon">
    @stack('styles')
</head>

<body>

    <button class="menu-toggle" id="menuToggle">
        <i class="bi bi-list"></i>
    </button>


    <div class="sidebar-overlay" id="sidebarOverlay"></div>

    <div class="sidebar" id="sidebar">
        <div class="logo">
            <h3><i class="bi bi-building"></i> BOQ Pro</h3>
            <p>Sistem Manajemen Konstruksi</p>
        </div>
        <ul class="nav-menu">

            <li class="nav-item">
                <a href="{{ route('rab.buat') }}" class="nav-link-custom {{ request()->is('rab*') ? 'active' : '' }}"
                    data-page="rab">
                    <i class="bi bi-file-earmark-spreadsheet"></i>
                    <span>Buat BOQ</span>
                </a>
            </li>

        </ul>
    </div>

    <div class="main-content">

        <div class="topbar">
            <h4 id="page-title">@yield('title', 'Dashboard')</h4>
            <div class="user-info">
                <div class="user-details">
                    <div style="font-weight: 600; color: #1a1f36;">Admin User</div>
                    <div style="font-size: 0.85rem; color: #6c757d;">Administrator</div>
                </div>
                <div class="user-avatar">AU</div>
            </div>
        </div>


        <div class="content-area">
            @yield('content')
        </div>
    </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
    <script src="https://code.jquery.com/jquery-3.6.0.min.js"></script>
    <script src="https://cdn.datatables.net/1.13.6/js/jquery.dataTables.min.js"></script>
    <script src="https://cdn.datatables.net/1.13.6/js/dataTables.bootstrap5.min.js"></script>

    <script src="https://cdn.jsdelivr.net/npm/sweetalert2@11"></script>
    @stack('scripts')
</body>

</html>
