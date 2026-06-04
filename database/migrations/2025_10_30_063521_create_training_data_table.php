<?php

use Illuminate\Support\Facades\Schema;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Database\Migrations\Migration;

return new class extends Migration
{
    /**
     * Run the migrations.
     */
    public function up(): void
    {
        Schema::create('training_data', function (Blueprint $table) {
            $table->id();
            $table->enum('jenis_proyek', ['SPBU', 'Tangki', 'Pipa']);
            $table->float('luas_area')->nullable();
            $table->float('volume_pekerjaan')->nullable();
            $table->integer('jumlah_tenaga_kerja')->nullable();
            $table->integer('durasi_hari')->nullable();
            $table->decimal('biaya_total', 15, 2)->nullable();
        });
    }

    /**
     * Reverse the migrations.
     */
    public function down(): void
    {
        Schema::dropIfExists('training_data');
    }
};
