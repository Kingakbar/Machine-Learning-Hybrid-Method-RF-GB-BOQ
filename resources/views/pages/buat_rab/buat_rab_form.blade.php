@extends('pages.layout.layouts')
@section('title', 'Buat RAB')

@section('content')

    <div class="container-fluid px-4 py-4">
        <div class="row justify-content-center">
            <div class="col-lg-8 col-xl-7">


                <div class="mb-4">
                    <h2 class="fw-bold text-dark mb-2">Generate BOQ</h2>
                    <p class="text-muted">Buat Bill of Quantity untuk proyek tangki Anda</p>
                </div>


                @if (session('error'))
                    <div class="alert alert-danger alert-dismissible fade show d-flex align-items-center" role="alert">
                        <i class="bi bi-exclamation-circle-fill me-2"></i>
                        <div>{{ session('error') }}</div>
                        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                    </div>
                @endif

                @if (session('success'))
                    <div class="alert alert-success alert-dismissible fade show d-flex align-items-center" role="alert">
                        <i class="bi bi-check-circle-fill me-2"></i>
                        <div>{{ session('success') }}</div>
                        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                    </div>
                @endif


                <div id="loadingBox" class="d-none">
                    <div class="card border-0 shadow-sm mb-4">
                        <div class="card-body text-center py-5">
                            <div class="spinner-border text-primary mb-3" role="status" style="width: 3rem; height: 3rem;">
                                <span class="visually-hidden">Loading...</span>
                            </div>
                            <h5 class="text-dark mb-2">Sedang Generate BOQ</h5>
                            <p class="text-muted mb-0">Mohon tunggu, proses ini mungkin memakan waktu beberapa saat...</p>
                        </div>
                    </div>
                </div>


                <div class="card border-0 shadow-sm" id="formCard">
                    <div class="card-body p-4 p-md-5">
                        <form id="boqForm" action="{{ url('/generate-boq') }}" method="POST">
                            @csrf


                            <div class="mb-4">
                                <label class="form-label fw-semibold text-dark mb-2">
                                    <i class="bi bi-folder me-2 text-primary"></i>Nama Proyek
                                </label>
                                <input type="text" name="project_name" class="form-control form-control-lg border-2"
                                    placeholder="Masukkan nama proyek" required>
                                <div class="form-text">Contoh: Proyek Tangki Air Bersih 2024</div>
                            </div>


                            <div class="mb-4">
                                <label class="form-label fw-semibold text-dark mb-2">
                                    <i class="bi bi-droplet me-2 text-primary"></i>Kapasitas Tangki
                                </label>
                                <div class="input-group input-group-lg">
                                    <input type="number" name="kapasitas" class="form-control border-2" value="500"
                                        readonly>
                                    <span class="input-group-text bg-light border-2">KL</span>
                                </div>
                                <div class="form-text">Kapasitas standar per tangki</div>
                            </div>


                            <div class="mb-4">
                                <label class="form-label fw-semibold text-dark mb-2">
                                    <i class="bi bi-123 me-2 text-primary"></i>Jumlah Tangki
                                </label>
                                <input type="number" name="jumlah_tangki" class="form-control form-control-lg border-2"
                                    min="1" placeholder="Masukkan jumlah tangki" required>
                                <div class="form-text">Minimal 1 tangki</div>
                            </div>


                            <div class="d-grid gap-2 mt-5">
                                <button id="submitBtn" type="submit"
                                    class="btn btn-primary btn-lg py-3 fw-semibold shadow-sm">
                                    <i class="bi bi-file-earmark-text me-2"></i>
                                    Generate BOQ
                                </button>
                            </div>

                        </form>
                    </div>


                    <div class="card-footer bg-light border-0 p-4">
                        <div class="d-flex align-items-center text-muted small">
                            <i class="bi bi-info-circle me-2"></i>
                            <span>BOQ akan dihasilkan dalam format Excel yang siap diunduh</span>
                        </div>
                    </div>
                </div>

            </div>
        </div>
    </div>

    @if (session('download'))
        <script>
            window.onload = function() {
                document.getElementById('loadingBox')?.classList.add('d-none');
                document.getElementById('formCard')?.classList.remove('d-none');
                document.getElementById('submitBtn').disabled = false;
                document.getElementById('submitBtn').innerHTML = '<i class="bi bi-file-earmark-text me-2"></i>Generate BOQ';

                window.location.href = "{{ route('download.boq', ['filename' => session('download')]) }}";
            }
        </script>
    @endif

    <script>
        document.getElementById('boqForm').addEventListener('submit', function() {

            document.getElementById('loadingBox').classList.remove('d-none');
            document.getElementById('formCard').classList.add('d-none');


            document.getElementById('submitBtn').disabled = true;
            document.getElementById('submitBtn').innerHTML =
                '<span class="spinner-border spinner-border-sm me-2"></span>Memproses...';
        });
    </script>

    <style>
        .form-control:focus,
        .form-select:focus {
            border-color: #0d6efd;
            box-shadow: 0 0 0 0.25rem rgba(13, 110, 253, 0.15);
        }

        .form-control-lg {
            padding: 0.75rem 1rem;
        }

        .card {
            transition: all 0.3s ease;
        }

        .btn-primary {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border: none;
            transition: all 0.3s ease;
        }

        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
        }

        .btn-primary:active {
            transform: translateY(0);
        }

        .alert {
            border-radius: 12px;
            border-left: 4px solid;
        }

        .alert-success {
            background-color: #d1f2eb;
            border-left-color: #28a745;
            color: #155724;
        }

        .alert-danger {
            background-color: #f8d7da;
            border-left-color: #dc3545;
            color: #721c24;
        }

        .card {
            border-radius: 16px;
            overflow: hidden;
        }

        .spinner-border {
            border-width: 3px;
        }

        @media (max-width: 768px) {
            .card-body {
                padding: 1.5rem !important;
            }
        }
    </style>

@endsection
