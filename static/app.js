// Tejas Masala Inventory Management System Client Logic

document.addEventListener("DOMContentLoaded", () => {
    // Current application state
    const state = {
        activeTab: "dashboard",
        dashboardLocked: true,
        dashboardTimer: null,
        dashboardTimeLeft: 0,
        
        locationsLocked: true,
        selectedStockRow: null,
        selectedWorkerRow: null,
        selectedCustomerRow: null,
        selectedLocationRow: null,
        
        // Cache data lists
        workers: [],
        customers: [],
        locations: [],
        
        // Billing State
        billingItems: [],

        // Chart Instance
        salesChartInstance: null
    };

    // DOM Elements Cache
    const el = {
        navItems: document.querySelectorAll(".nav-item"),
        tabPanels: document.querySelectorAll(".tab-panel"),
        pageTitle: document.getElementById("page-title"),
        
        // Theme Toggle
        btnThemeToggle: document.getElementById("btn-theme-toggle"),
        
        // Lock controls
        lblLockStatus: document.getElementById("lbl-lock-status"),
        unlockForm: document.getElementById("unlock-form-container"),
        txtPass: document.getElementById("txt-pass"),
        btnUnlock: document.getElementById("btn-unlock"),
        btnLock: document.getElementById("btn-lock"),
        
        // Dashboard Tab
        statsVal: {
            stockVal: document.querySelector("#card-stock-val .stat-value"),
            stockSub: document.querySelector("#card-stock-val .stat-subtext"),
            salesVal: document.getElementById("val-total-sales"),
            salesSub: document.querySelector("#card-sales .stat-subtext"),
            dailySalesVal: document.getElementById("val-daily-sales"),
            weeklySalesVal: document.getElementById("val-weekly-sales"),
            custCreditVal: document.querySelector("#card-cust-credit .stat-value"),
            workerOwedVal: document.querySelector("#card-worker-salary .stat-value"),
            workerCreditVal: document.querySelector("#card-worker-credit .stat-value")
        },
        tableRecentActivities: document.querySelector("#table-recent-activities tbody"),
        dashboardLocationsList: document.getElementById("dashboard-locations-list"),
        lblDashboardTotalStock: document.getElementById("lbl-dashboard-total-stock"),
        lblDashboardLastCheck: document.getElementById("lbl-dashboard-last-check"),
        btnViewFullStock: document.getElementById("btn-view-full-stock"),
        
        // Inventory Tab
        btnAddStockModal: document.getElementById("btn-add-stock-modal"),
        btnDeleteStock: document.getElementById("btn-delete-stock"),
        comboFilterType: document.getElementById("combo-filter-type"),
        comboFilterName: document.getElementById("combo-filter-name"),
        txtSearch: document.getElementById("txt-search"),
        btnRefreshInventory: document.getElementById("btn-refresh-inventory"),
        tableInventory: document.querySelector("#table-inventory tbody"),
        
        // Operations Tab
        formStockTransfer: document.getElementById("form-stock-transfer"),
        comboTransSrcType: document.getElementById("combo-trans-src-type"),
        comboTransSrcName: document.getElementById("combo-trans-src-name"),
        comboTransTgtType: document.getElementById("combo-trans-tgt-type"),
        comboTransTgtName: document.getElementById("combo-trans-tgt-name"),
        comboTransProduct: document.getElementById("combo-trans-product"),
        comboTransProdType: document.getElementById("combo-trans-prod-type"),
        lblSrcStock: document.getElementById("lbl-src-stock"),
        numTransQty: document.getElementById("num-trans-qty"),
        
        formSalesLog: document.getElementById("form-sales-log"),
        comboSaleSrcType: document.getElementById("combo-sale-src-type"),
        comboSaleSrcName: document.getElementById("combo-sale-src-name"),
        comboSaleCustomer: document.getElementById("combo-sale-customer"),
        comboSaleProduct: document.getElementById("combo-sale-product"),
        comboSaleProdType: document.getElementById("combo-sale-prod-type"),
        lblSaleStock: document.getElementById("lbl-sale-stock"),
        numSaleQty: document.getElementById("num-sale-qty"),
        numSalePrice: document.getElementById("num-sale-price"),
        chkCredit: document.getElementById("chk-credit"),
        btnReloadOperations: document.getElementById("btn-reload-operations"),
        
        // Locations Tab
        locationsLockScreen: document.getElementById("locations-lock-screen"),
        locationsUnlockedContent: document.getElementById("locations-unlocked-content"),
        txtPassLoc: document.getElementById("txt-pass-loc"),
        btnUnlockLoc: document.getElementById("btn-unlock-loc"),
        btnLockLoc: document.getElementById("btn-lock-loc"),
        tableLocations: document.querySelector("#table-locations tbody"),
        formLocation: document.getElementById("form-location"),
        txtLocId: document.getElementById("txt-loc-id"),
        comboLocType: document.getElementById("combo-loc-type"),
        txtLocName: document.getElementById("txt-loc-name"),
        txtLocAddress: document.getElementById("txt-loc-address"),
        btnSaveLocation: document.getElementById("btn-save-location"),
        btnDeleteLocation: document.getElementById("btn-delete-location"),
        btnClearLocation: document.getElementById("btn-clear-location"),
        lblLocationFormTitle: document.getElementById("lbl-location-form-title"),
        
        // Workers Tab
        tableWorkers: document.querySelector("#table-workers tbody"),
        btnAddWorkerModal: document.getElementById("btn-add-worker-modal"),
        btnSalaryCredit: document.getElementById("btn-salary-credit"),
        btnPayout: document.getElementById("btn-payout"),
        btnAdvance: document.getElementById("btn-advance"),
        tableWorkerHistory: document.querySelector("#table-worker-history tbody"),
        
        // Customers Tab
        tableCustomers: document.querySelector("#table-customers tbody"),
        btnAddCustomerModal: document.getElementById("btn-add-customer-modal"),
        btnRecordPayment: document.getElementById("btn-record-payment"),
        tableCustomerHistory: document.querySelector("#table-customer-history tbody"),
        
        // Sync Tab
        fileExcelImport: document.getElementById("file-excel-import"),
        lblImportFilename: document.getElementById("lbl-import-filename"),
        btnExcelImportSubmit: document.getElementById("btn-excel-import-submit"),
        fileFirebaseJson: document.getElementById("file-firebase-json"),
        lblFirebaseFilename: document.getElementById("lbl-firebase-filename"),
        lblFirebaseConfigPath: document.getElementById("lbl-firebase-config-path"),
        txtFirebaseDbUrl: document.getElementById("txt-firebase-db-url"),
        btnSaveFirebaseConfig: document.getElementById("btn-save-firebase-config"),
        btnTestFirebaseConn: document.getElementById("btn-test-firebase-conn"),
        btnCloudBackup: document.getElementById("btn-cloud-backup"),
        btnCloudRestore: document.getElementById("btn-cloud-restore"),
        
        // Logs Tab
        comboLogsCategory: document.getElementById("combo-logs-category"),
        txtSearchLogs: document.getElementById("txt-search-logs"),
        btnRefreshLogs: document.getElementById("btn-refresh-logs"),
        tableLogs: document.querySelector("#table-logs tbody"),
        
        // Modals
        modalStock: document.getElementById("modal-stock"),
        formStockRecord: document.getElementById("form-stock-record"),
        txtStockName: document.getElementById("txt-stock-name"),
        numStockPurchase: document.getElementById("num-stock-purchase"),
        numStockMrp: document.getElementById("num-stock-mrp"),
        numStockQty: document.getElementById("num-stock-qty"),
        txtStockProdType: document.getElementById("txt-stock-prod-type"),
        comboStockLocType: document.getElementById("combo-stock-loc-type"),
        comboStockLocName: document.getElementById("combo-stock-loc-name"),
        lblStockModalTitle: document.getElementById("lbl-stock-modal-title"),
        
        modalWorker: document.getElementById("modal-worker"),
        formWorkerRecord: document.getElementById("form-worker-record"),
        txtWorkerName: document.getElementById("txt-worker-name"),
        txtWorkerPhone: document.getElementById("txt-worker-phone"),
        numWorkerRate: document.getElementById("num-worker-rate"),
        
        modalWorkerTx: document.getElementById("modal-worker-tx"),
        formWorkerTx: document.getElementById("form-worker-tx"),
        txtWorkerTxType: document.getElementById("txt-worker-tx-type"),
        lblWorkerTxModalTitle: document.getElementById("lbl-worker-tx-modal-title"),
        numWorkerTxAmount: document.getElementById("num-worker-tx-amount"),
        txtWorkerTxNotes: document.getElementById("txt-worker-tx-notes"),
        
        modalCustomer: document.getElementById("modal-customer"),
        formCustomerRecord: document.getElementById("form-customer-record"),
        txtCustomerName: document.getElementById("txt-customer-name"),
        txtCustomerPhone: document.getElementById("txt-customer-phone"),
        
        modalCustomerPayment: document.getElementById("modal-customer-payment"),
        formCustomerPayment: document.getElementById("form-customer-payment"),
        lblCustomerCurrentCredit: document.getElementById("lbl-customer-current-credit"),
        numCustomerPaymentAmount: document.getElementById("num-customer-payment-amount"),
        txtCustomerPaymentNotes: document.getElementById("txt-customer-payment-notes"),
        
        // Billing Tab elements
        txtBillInvoiceNum: document.getElementById("txt-bill-invoice-num"),
        txtBillInvoiceDate: document.getElementById("txt-bill-invoice-date"),
        comboBillCustType: document.getElementById("combo-bill-cust-type"),
        grpBillWalkinName: document.getElementById("grp-bill-walkin-name"),
        txtBillCustName: document.getElementById("txt-bill-cust-name"),
        grpBillRegisteredCust: document.getElementById("grp-bill-registered-cust"),
        comboBillCustomer: document.getElementById("combo-bill-customer"),
        comboBillSrcType: document.getElementById("combo-bill-src-type"),
        comboBillSrcName: document.getElementById("combo-bill-src-name"),
        comboBillProduct: document.getElementById("combo-bill-product"),
        comboBillProdType: document.getElementById("combo-bill-prod-type"),
        lblBillAvailStock: document.getElementById("lbl-bill-avail-stock"),
        numBillQty: document.getElementById("num-bill-qty"),
        numBillPrice: document.getElementById("num-bill-price"),
        btnAddBillItem: document.getElementById("btn-add-bill-item"),
        tableBillItems: document.querySelector("#table-bill-items tbody"),
        lblBillSubtotal: document.getElementById("lbl-bill-subtotal"),
        comboBillGst: document.getElementById("combo-bill-gst"),
        lblBillGstAmount: document.getElementById("lbl-bill-gst-amount"),
        numBillDiscount: document.getElementById("num-bill-discount"),
        lblBillTotal: document.getElementById("lbl-bill-total"),
        chkBillCredit: document.getElementById("chk-bill-credit"),
        btnPrintBill: document.getElementById("btn-print-bill"),
        btnClearBill: document.getElementById("btn-clear-bill"),

        // Settlement Tab elements
        formSettlement: document.getElementById("form-settlement"),
        comboSettleSrcType: document.getElementById("combo-settle-src-type"),
        comboSettleSrcName: document.getElementById("combo-settle-src-name"),
        comboSettleProduct: document.getElementById("combo-settle-product"),
        comboSettleProdType: document.getElementById("combo-settle-prod-type"),
        lblSettleStock: document.getElementById("lbl-settle-stock"),
        numSettleQty: document.getElementById("num-settle-qty"),
        txtSettleNotes: document.getElementById("txt-settle-notes"),
        tableRecentSettlements: document.querySelector("#table-recent-settlements tbody")
    };

    // ==========================================
    // Theme Management (Light / Dark Mode)
    // ==========================================
    const initTheme = () => {
        const savedTheme = localStorage.getItem("tm_theme") || "dark";
        document.body.setAttribute("data-theme", savedTheme);

        if (el.btnThemeToggle) {
            el.btnThemeToggle.addEventListener("click", () => {
                const currentTheme = document.body.getAttribute("data-theme") || "dark";
                const newTheme = currentTheme === "dark" ? "light" : "dark";
                document.body.setAttribute("data-theme", newTheme);
                localStorage.setItem("tm_theme", newTheme);

                // If currently on dashboard, refresh the chart to adapt colors
                if (state.activeTab === "dashboard") {
                    loadDashboardStats();
                }
            });
        }
    };
    initTheme();

    // Helper functions for alerts and confirmations
    const showMessage = (title, message, isError = false) => {
        alert(`${title}\n\n${message}`);
    };

    const askConfirmation = (title, message) => {
        return confirm(`${title}\n\n${message}`);
    };

    // ==========================================
    // Navigation / Tab Switching
    // ==========================================
    const switchTab = (tabName) => {
        state.activeTab = tabName;
        
        // Update sidebar items active state
        el.navItems.forEach(btn => {
            if (btn.getAttribute("data-tab") === tabName) {
                btn.classList.add("active");
            } else {
                btn.classList.remove("active");
            }
        });

        // Update tab panels display
        el.tabPanels.forEach(panel => {
            if (panel.id === `panel-${tabName}`) {
                panel.classList.add("active");
            } else {
                panel.classList.remove("active");
            }
        });

        // Set title
        const titles = {
            dashboard: "Dashboard",
            inventory: "Inventory Records",
            transfer: "Operations: Stock Transfer & Sales",
            locations: "Manage Locations",
            workers: "Worker Salary & Credit Management",
            customers: "Customer Credit Management",
            billing: "Billing & Invoicing",
            settlement: "Stock Settlement",
            sync: "Excel & Firebase Synchronization",
            logs: "System Activity & Audit Logs"
        };
        el.pageTitle.innerText = titles[tabName] || "Tejas Masala ERP";

        // Trigger corresponding data reloads
        triggerTabReload(tabName);
    };

    const triggerTabReload = (tabName) => {
        switch(tabName) {
            case "dashboard":
                loadDashboardStats();
                break;
            case "inventory":
                refreshInventoryFilters().then(() => loadInventoryTable());
                break;
            case "transfer":
                loadOperationsDropdowns();
                break;
            case "locations":
                if (!state.locationsLocked) {
                    loadLocationsTable();
                }
                break;
            case "workers":
                loadWorkersTable();
                break;
            case "customers":
                loadCustomersTable();
                break;
            case "sync":
                loadFirebaseSettings();
                break;
            case "billing":
                initBillingTab();
                break;
            case "settlement":
                loadSettlementDropdowns();
                loadRecentSettlementsTable();
                break;
            case "logs":
                loadLogsTable();
                break;
        }
    };

    // Bind sidebar buttons
    el.navItems.forEach(btn => {
        btn.addEventListener("click", () => {
            switchTab(btn.getAttribute("data-tab"));
        });
    });

    if (el.btnViewFullStock) {
        el.btnViewFullStock.addEventListener("click", (e) => {
            e.preventDefault();
            switchTab("inventory");
        });
    }

    // ==========================================
    // Dashboard Lock / Password Verification
    // ==========================================
    const checkUnlock = () => {
        const pass = el.txtPass.value;
        if (pass === "1234") {
            state.dashboardLocked = false;
            state.dashboardTimeLeft = 120;
            
            // Toggle view elements
            el.unlockForm.style.display = "none";
            el.btnLock.style.display = "block";
            el.lblLockStatus.innerText = "🔓 Unlocked (120s)";
            el.lblLockStatus.className = "status-unlocked";
            
            // Start Timer countdown
            if (state.dashboardTimer) clearInterval(state.dashboardTimer);
            state.dashboardTimer = setInterval(timerTick, 1000);
            
            el.txtPass.value = "";
            loadDashboardStats();
        } else {
            showMessage("Access Denied", "Incorrect password! Try '1234'.", true);
            el.txtPass.value = "";
        }
    };

    const lockDashboard = () => {
        state.dashboardLocked = true;
        if (state.dashboardTimer) {
            clearInterval(state.dashboardTimer);
            state.dashboardTimer = null;
        }
        
        el.unlockForm.style.display = "flex";
        el.btnLock.style.display = "none";
        el.lblLockStatus.innerText = "🔒 Locked";
        el.lblLockStatus.className = "status-locked";
        
        loadDashboardStats();
    };

    const timerTick = () => {
        state.dashboardTimeLeft--;
        if (state.dashboardTimeLeft <= 0) {
            lockDashboard();
        } else {
            el.lblLockStatus.innerText = `🔓 Unlocked (${state.dashboardTimeLeft}s)`;
        }
    };

    el.btnUnlock.addEventListener("click", checkUnlock);
    el.txtPass.addEventListener("keyup", (e) => {
        if (e.key === "Enter") checkUnlock();
    });
    el.btnLock.addEventListener("click", lockDashboard);

    const renderSalesTrendChart = (dailySales) => {
        const canvas = document.getElementById("chart-sales-trend");
        if (!canvas) return;
        const ctx = canvas.getContext("2d");
        
        // Destroy existing chart to prevent overlap bugs
        if (state.salesChartInstance) {
            state.salesChartInstance.destroy();
            state.salesChartInstance = null;
        }

        let labels = [];
        let dataItems = [];
        let dataTx = [];

        if (state.dashboardLocked || !dailySales || dailySales.length === 0) {
            // Placeholder data
            labels = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
            dataItems = [0, 0, 0, 0, 0, 0, 0];
            dataTx = [0, 0, 0, 0, 0, 0, 0];
        } else {
            labels = dailySales.map(d => d.day);
            dataItems = dailySales.map(d => d.items_sold);
            dataTx = dailySales.map(d => d.tx_count);
        }

        const isLight = document.body.getAttribute("data-theme") === "light";
        const gridColor = isLight ? "rgba(0, 0, 0, 0.08)" : "rgba(255, 255, 255, 0.08)";
        const textColor = isLight ? "#64748b" : "#94a3b8";

        state.salesChartInstance = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'Items Sold',
                        data: dataItems,
                        borderColor: '#f97316', // accent orange
                        backgroundColor: 'rgba(249, 115, 22, 0.1)',
                        borderWidth: 3,
                        tension: 0.4,
                        fill: true,
                        yAxisID: 'y'
                    },
                    {
                        label: 'Sales Transactions',
                        data: dataTx,
                        borderColor: '#3b82f6', // blue
                        backgroundColor: 'rgba(59, 130, 246, 0.1)',
                        borderWidth: 2,
                        tension: 0.4,
                        fill: false,
                        yAxisID: 'y1',
                        borderDash: [5, 5]
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        labels: {
                            color: textColor,
                            font: { family: 'Outfit', weight: '600' }
                        }
                    },
                    tooltip: {
                        enabled: !state.dashboardLocked
                    }
                },
                scales: {
                    x: {
                        grid: { color: gridColor },
                        ticks: { color: textColor, font: { family: 'Outfit' } }
                    },
                    y: {
                        type: 'linear',
                        display: true,
                        position: 'left',
                        grid: { color: gridColor },
                        ticks: { color: textColor, font: { family: 'Outfit' } },
                        title: {
                            display: true,
                            text: 'Items Sold (Qty)',
                            color: '#f97316',
                            font: { family: 'Outfit', weight: 'bold' }
                        }
                    },
                    y1: {
                        type: 'linear',
                        display: true,
                        position: 'right',
                        grid: { drawOnChartArea: false },
                        ticks: { color: textColor, font: { family: 'Outfit' } },
                        title: {
                            display: true,
                            text: 'Transactions Count',
                            color: '#3b82f6',
                            font: { family: 'Outfit', weight: 'bold' }
                        }
                    }
                }
            }
        });
    };

    const renderLocationStats = (locationStats) => {
        const container = el.dashboardLocationsList;
        if (!container) return;
        container.innerHTML = "";

        const getFormattedTime = () => {
            const now = new Date();
            let hours = now.getHours();
            const minutes = String(now.getMinutes()).padStart(2, '0');
            const ampm = hours >= 12 ? 'pm' : 'am';
            hours = hours % 12;
            hours = hours ? hours : 12;
            return `${hours}:${minutes} ${ampm}`;
        };

        const iconGodown = `<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 22H2M20 22V8l-8-4-8 4v14M6 22V11M14 22V11M10 22V15h4"/></svg>`;
        const iconShop = `<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 9.58A6 6 0 1 1 4 9.58M3 21h18M5 21V10.85M19 21V10.85M9 21v-4a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v4"/></svg>`;
        const iconCold = `<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="2" x2="12" y2="22"></line><line x1="2" y1="12" x2="22" y2="12"></line><path d="m20 16-4-4 4-4M4 8l4 4-4 4M16 4l-4 4-4-4M8 20l4-4 4 4"/></svg>`;

        if (state.dashboardLocked || !locationStats || locationStats.length === 0) {
            // Render locked placeholders
            if (el.lblDashboardTotalStock) el.lblDashboardTotalStock.innerText = "*** items/kg total stock";
            if (el.lblDashboardLastCheck) el.lblDashboardLastCheck.innerText = "Last inventory check · --:--";

            const placeholders = [
                { name: "Central Godown", type: "godown", icon: iconGodown },
                { name: "Itwari Shop", type: "shop", icon: iconShop },
                { name: "Cold Storage Unit", type: "cold-storage", icon: iconCold }
            ];

            placeholders.forEach(p => {
                const item = document.createElement("div");
                item.className = "location-progress-item";
                item.innerHTML = `
                    <div class="location-icon-container ${p.type}">
                        ${p.icon}
                    </div>
                    <div class="location-details-wrapper">
                        <div class="location-text-row">
                            <span class="location-name-label">${p.name}</span>
                            <div class="location-stats-label">
                                <span class="qty-val">*** items/kg stored</span>
                                <span class="price-val">₹*****</span>
                            </div>
                        </div>
                        <div class="progress-bar-container">
                            <div class="progress-bar-fill ${p.type}" style="width: 0%;"></div>
                        </div>
                    </div>
                `;
                container.appendChild(item);
            });
            return;
        }

        const formatValuation = (num) => {
            if (num >= 100000) {
                return '₹' + (num / 100000).toFixed(2) + 'L';
            }
            return '₹' + Number(num).toLocaleString('en-IN', { maximumFractionDigits: 0 });
        };
        const formatQty = (num) => Number(num).toLocaleString('en-IN');

        // Calculate and update footer total
        const grandTotalQty = locationStats.reduce((sum, loc) => sum + loc.total_qty, 0);
        if (el.lblDashboardTotalStock) {
            el.lblDashboardTotalStock.innerText = `${formatQty(grandTotalQty)} items/kg total stock`;
        }
        if (el.lblDashboardLastCheck) {
            el.lblDashboardLastCheck.innerText = `Last inventory check · ${getFormattedTime()}`;
        }

        locationStats.forEach(loc => {
            const item = document.createElement("div");
            item.className = "location-progress-item";
            
            let typeClass = "godown";
            let iconMarkup = iconGodown;
            if (loc.type === "shop") {
                typeClass = "shop";
                iconMarkup = iconShop;
            } else if (loc.type === "cold storage") {
                typeClass = "cold-storage";
                iconMarkup = iconCold;
            }

            item.innerHTML = `
                <div class="location-icon-container ${typeClass}">
                    ${iconMarkup}
                </div>
                <div class="location-details-wrapper">
                    <div class="location-text-row">
                        <span class="location-name-label">${loc.name}</span>
                        <div class="location-stats-label">
                            <span class="qty-val">${formatQty(loc.total_qty)} items/kg stored</span>
                            <span class="price-val">${formatValuation(loc.total_val)}</span>
                        </div>
                    </div>
                    <div class="progress-bar-container">
                        <div class="progress-bar-fill ${typeClass}" style="width: ${loc.percentage}%;"></div>
                    </div>
                </div>
            `;
            container.appendChild(item);
        });
    };

    // ==========================================
    // Dashboard Data Retrieval
    // ==========================================
    const loadDashboardStats = () => {
        fetch("/api/stats")
            .then(res => res.json())
            .then(stats => {
                if (state.dashboardLocked) {
                    el.statsVal.stockVal.innerText = "Rs. *****";
                    el.statsVal.stockSub.innerText = "Godowns: Rs. ***** | Shops: Rs. *****";
                    el.statsVal.salesVal.innerText = "Rs. *****";
                    el.statsVal.salesSub.innerText = "***** sales | ***** items sold";
                    if (el.statsVal.dailySalesVal) el.statsVal.dailySalesVal.innerText = "Rs. *****";
                    if (el.statsVal.weeklySalesVal) el.statsVal.weeklySalesVal.innerText = "Rs. *****";
                    el.statsVal.custCreditVal.innerText = "Rs. *****";
                    el.statsVal.workerOwedVal.innerText = "Rs. *****";
                    el.statsVal.workerCreditVal.innerText = "Rs. *****";
                    
                    renderSalesTrendChart(null);
                    renderLocationStats(null);
                } else {
                    const formatNum = (val) => Number(val).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
                    el.statsVal.stockVal.innerText = `Rs. ${formatNum(stats.godown_val + stats.shop_val)}`;
                    el.statsVal.stockSub.innerText = `Godowns: Rs. ${formatNum(stats.godown_val)} | Shops: Rs. ${formatNum(stats.shop_val)}`;
                    el.statsVal.salesVal.innerText = `Rs. ${formatNum(stats.sales_revenue)}`;
                    el.statsVal.salesSub.innerText = `${stats.sales_count} sales | ${stats.items_sold} items sold`;
                    if (el.statsVal.dailySalesVal) el.statsVal.dailySalesVal.innerText = `Rs. ${formatNum(stats.today_sales)}`;
                    if (el.statsVal.weeklySalesVal) el.statsVal.weeklySalesVal.innerText = `Rs. ${formatNum(stats.weekly_sales)}`;
                    el.statsVal.custCreditVal.innerText = `Rs. ${formatNum(stats.customer_credit)}`;
                    el.statsVal.workerOwedVal.innerText = `Rs. ${formatNum(stats.worker_owed)}`;
                    el.statsVal.workerCreditVal.innerText = `Rs. ${formatNum(stats.worker_advance)}`;
                    
                    renderSalesTrendChart(stats.daily_sales);
                    renderLocationStats(stats.location_stats);
                }
            })
            .catch(err => console.error("Failed to load stats", err));

        // Load recent activity transfers list
        fetch("/api/recent-transfers")
            .then(res => res.json())
            .then(rows => {
                el.tableRecentActivities.innerHTML = "";
                if (rows.length === 0) {
                    el.tableRecentActivities.innerHTML = `<tr><td colspan="6" class="empty-message">No recent transactions recorded</td></tr>`;
                    return;
                }
                rows.forEach(r => {
                    const tr = document.createElement("tr");
                    let typeText = "Transfer";
                    if (r.target_type === 'customer') {
                        if (r.notes && r.notes.includes("Sale (Cash)")) {
                            typeText = "Sale (Cash)";
                        } else {
                            typeText = "Sale (Credit)";
                        }
                    } else if (r.target_type === 'settlement') {
                        typeText = "Settlement";
                    }
                    const qtyText = state.dashboardLocked ? "***" : r.quantity;
                    const prodInfo = r.product_type ? `${r.product_name} (${r.product_type})` : r.product_name;
                    
                    tr.innerHTML = `
                        <td>${r.date}</td>
                        <td>${typeText}</td>
                        <td>${r.source_name}</td>
                        <td>${r.target_name}</td>
                        <td>${prodInfo}</td>
                        <td>${qtyText}</td>
                    `;
                    el.tableRecentActivities.appendChild(tr);
                });
            })
            .catch(err => console.error("Failed to load recent activity", err));
    };

    // ==========================================
    // Inventory Stock Control
    // ==========================================
    const refreshInventoryFilters = async () => {
        // Clear filter name dropdown first
        const selectedType = el.comboFilterType.value;
        
        el.comboFilterName.innerHTML = `<option value="All">All</option>`;
        
        let typesToQuery = [];
        if (selectedType === "All") {
            typesToQuery = ["godown", "shop", "cold storage"];
        } else {
            typesToQuery = [selectedType];
        }

        for (const type of typesToQuery) {
            try {
                const res = await fetch(`/api/location-names/${type}`);
                const names = await res.json();
                names.forEach(name => {
                    const opt = document.createElement("option");
                    opt.value = name;
                    opt.textContent = name;
                    el.comboFilterName.appendChild(opt);
                });
            } catch(e) {
                console.error("Failed loading location names for filter", e);
            }
        }
    };

    const loadInventoryTable = () => {
        state.selectedStockRow = null;
        el.btnDeleteStock.disabled = true;

        const filterType = el.comboFilterType.value;
        const filterName = el.comboFilterName.value;
        const searchQuery = el.txtSearch.value.trim().toLowerCase();

        fetch("/api/inventory")
            .then(res => res.json())
            .then(rows => {
                el.tableInventory.innerHTML = "";
                
                // Filter rows client-side
                const filtered = rows.filter(r => {
                    if (filterType !== "All" && r.location_type !== filterType) return false;
                    if (filterName !== "All" && r.location_name !== filterName) return false;
                    if (searchQuery && !r.name.toLowerCase().includes(searchQuery)) return false;
                    return true;
                });

                if (filtered.length === 0) {
                    el.tableInventory.innerHTML = `<tr><td colspan="7" class="empty-message">No stock matching filter criteria</td></tr>`;
                    return;
                }

                filtered.forEach((r, idx) => {
                    const tr = document.createElement("tr");
                    tr.dataset.idx = idx;
                    tr.dataset.name = r.name;
                    tr.dataset.purchase = r.purchase_price;
                    tr.dataset.mrp = r.mrp;
                    tr.dataset.qty = r.quantity;
                    tr.dataset.type = r.product_type || "";
                    tr.dataset.loctype = r.location_type;
                    tr.dataset.locname = r.location_name;

                    tr.innerHTML = `
                        <td>${r.name}</td>
                        <td>${Number(r.purchase_price).toFixed(2)}</td>
                        <td>${Number(r.mrp).toFixed(2)}</td>
                        <td>${r.quantity}</td>
                        <td>${r.product_type || ''}</td>
                        <td>${r.location_type}</td>
                        <td>${r.location_name}</td>
                    `;
                    
                    tr.addEventListener("click", () => {
                        document.querySelectorAll("#table-inventory tbody tr").forEach(row => row.classList.remove("selected"));
                        tr.classList.add("selected");
                        state.selectedStockRow = tr.dataset;
                        el.btnDeleteStock.disabled = false;
                    });

                    el.tableInventory.appendChild(tr);
                });
            })
            .catch(err => console.error("Failed to load inventory", err));
    };

    el.comboFilterType.addEventListener("change", () => {
        refreshInventoryFilters().then(() => loadInventoryTable());
    });
    el.comboFilterName.addEventListener("change", loadInventoryTable);
    el.txtSearch.addEventListener("input", loadInventoryTable);
    el.btnRefreshInventory.addEventListener("click", () => {
        refreshInventoryFilters().then(() => loadInventoryTable());
    });

    // Add/Update stock record modal opening & saving
    const populateStockModalNames = () => {
        const type = el.comboStockLocType.value;
        el.comboStockLocName.innerHTML = "";
        
        fetch(`/api/location-names/${type}`)
            .then(res => res.json())
            .then(names => {
                names.forEach(n => {
                    const opt = document.createElement("option");
                    opt.value = n;
                    opt.textContent = n;
                    el.comboStockLocName.appendChild(opt);
                });
            })
            .catch(err => console.error("Failed loading modal loc names", err));
    };

    el.comboStockLocType.addEventListener("change", populateStockModalNames);

    el.btnAddStockModal.addEventListener("click", () => {
        // If a row is selected, pre-fill it
        if (state.selectedStockRow) {
            el.lblStockModalTitle.innerText = "Update Stock Record";
            el.txtStockName.value = state.selectedStockRow.name;
            el.numStockPurchase.value = state.selectedStockRow.purchase;
            el.numStockMrp.value = state.selectedStockRow.mrp;
            el.numStockQty.value = state.selectedStockRow.qty;
            el.txtStockProdType.value = state.selectedStockRow.type;
            el.comboStockLocType.value = state.selectedStockRow.loctype;
            
            // Wait for dropdown populating before selecting loc name
            const targetName = state.selectedStockRow.locname;
            const type = el.comboStockLocType.value;
            el.comboStockLocName.innerHTML = "";
            
            fetch(`/api/location-names/${type}`)
                .then(res => res.json())
                .then(names => {
                    names.forEach(n => {
                        const opt = document.createElement("option");
                        opt.value = n;
                        opt.textContent = n;
                        if (n === targetName) opt.selected = true;
                        el.comboStockLocName.appendChild(opt);
                    });
                });
        } else {
            el.lblStockModalTitle.innerText = "Add Stock Record";
            el.txtStockName.value = "";
            el.numStockPurchase.value = "0.00";
            el.numStockMrp.value = "0.00";
            el.numStockQty.value = "100";
            el.txtStockProdType.value = "";
            el.comboStockLocType.selectedIndex = 0;
            populateStockModalNames();
        }
        
        el.modalStock.classList.add("active");
    });

    el.formStockRecord.addEventListener("submit", (e) => {
        e.preventDefault();
        
        const payload = {
            name: el.txtStockName.value.trim(),
            purchase_price: parseFloat(el.numStockPurchase.value),
            mrp: parseFloat(el.numStockMrp.value),
            quantity: parseInt(el.numStockQty.value),
            product_type: el.txtStockProdType.value.trim(),
            location_type: el.comboStockLocType.value,
            location_name: el.comboStockLocName.value
        };

        if (!payload.name || !payload.location_name) {
            showMessage("Warning", "Product name and location name are required! Please register a location under Manage Locations first if needed.", true);
            return;
        }

        fetch("/api/inventory", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        })
            .then(res => res.json())
            .then(data => {
                if (data.status === "success") {
                    showMessage("Success", "Inventory record updated successfully.");
                    el.modalStock.classList.remove("active");
                    loadInventoryTable();
                } else {
                    showMessage("Error", data.detail || "Failed to update record.", true);
                }
            })
            .catch(err => console.error("Error saving inventory", err));
    });

    el.btnDeleteStock.addEventListener("click", () => {
        if (!state.selectedStockRow) return;
        
        const row = state.selectedStockRow;
        
        // Passcode challenge for deletion
        const pass = prompt("Enter administrator passcode to authorize deletion:");
        if (pass === null) return; // User cancelled
        if (pass !== "1234") {
            showMessage("Access Denied", "Incorrect passcode!", true);
            return;
        }
        
        const confirmMsg = `Are you sure you want to delete the inventory record for product '${row.name}' variety '${row.type}' at ${row.loctype} '${row.locname}'?`;
        
        if (askConfirmation("Confirm Delete", confirmMsg)) {
            fetch("/api/inventory", {
                method: "DELETE",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    name: row.name,
                    product_type: row.type,
                    location_type: row.loctype,
                    location_name: row.locname
                })
            })
                .then(res => res.json())
                .then(data => {
                    if (data.status === "success") {
                        showMessage("Success", "Record deleted successfully.");
                        loadInventoryTable();
                    } else {
                        showMessage("Error", data.detail || "Failed to delete record.", true);
                    }
                })
                .catch(err => console.error("Error deleting record", err));
        }
    });

    // ==========================================
    // Operations Tab (Transfer & Sales)
    // ==========================================
    const loadOperationsDropdowns = () => {
        // Load products
        fetch("/api/product-names")
            .then(res => res.json())
            .then(products => {
                el.comboTransProduct.innerHTML = "";
                el.comboSaleProduct.innerHTML = "";
                products.forEach(p => {
                    const o1 = document.createElement("option");
                    o1.value = p; o1.textContent = p;
                    const o2 = document.createElement("option");
                    o2.value = p; o2.textContent = p;
                    el.comboTransProduct.appendChild(o1);
                    el.comboSaleProduct.appendChild(o2);
                });
                
                // Trigger variety dropdowns
                populateTransferProductTypes();
                populateSaleProductTypes();
            })
            .catch(err => console.error("Error loading product names", err));

        // Load Customers
        fetch("/api/customers")
            .then(res => res.json())
            .then(customers => {
                el.comboSaleCustomer.innerHTML = "";
                customers.forEach(c => {
                    const opt = document.createElement("option");
                    opt.value = c.id;
                    opt.textContent = c.name;
                    el.comboSaleCustomer.appendChild(opt);
                });
            })
            .catch(err => console.error("Error loading customers list", err));

        populateTransferSources();
        populateTransferTargets();
        populateSaleSources();
    };

    const populateTransferSources = () => {
        const type = el.comboTransSrcType.value;
        el.comboTransSrcName.innerHTML = "";
        fetch(`/api/location-names/${type}`)
            .then(res => res.json())
            .then(names => {
                names.forEach(n => {
                    const opt = document.createElement("option");
                    opt.value = n; opt.textContent = n;
                    el.comboTransSrcName.appendChild(opt);
                });
                updateTransferSrcStock();
            });
    };

    const populateTransferTargets = () => {
        const type = el.comboTransTgtType.value;
        el.comboTransTgtName.innerHTML = "";
        fetch(`/api/location-names/${type}`)
            .then(res => res.json())
            .then(names => {
                names.forEach(n => {
                    const opt = document.createElement("option");
                    opt.value = n; opt.textContent = n;
                    el.comboTransTgtName.appendChild(opt);
                });
            });
    };

    const populateSaleSources = () => {
        const type = el.comboSaleSrcType.value;
        el.comboSaleSrcName.innerHTML = "";
        fetch(`/api/location-names/${type}`)
            .then(res => res.json())
            .then(names => {
                names.forEach(n => {
                    const opt = document.createElement("option");
                    opt.value = n; opt.textContent = n;
                    el.comboSaleSrcName.appendChild(opt);
                });
                updateSaleStockLabel();
            });
    };

    const populateTransferProductTypes = () => {
        const prod = el.comboTransProduct.value;
        el.comboTransProdType.innerHTML = "";
        if (!prod) return;

        fetch(`/api/product-types/${encodeURIComponent(prod)}`)
            .then(res => res.json())
            .then(types => {
                types.forEach(t => {
                    const opt = document.createElement("option");
                    opt.value = t; opt.textContent = t || "(blank)";
                    el.comboTransProdType.appendChild(opt);
                });
                updateTransferSrcStock();
            });
    };

    const populateSaleProductTypes = () => {
        const prod = el.comboSaleProduct.value;
        el.comboSaleProdType.innerHTML = "";
        if (!prod) return;

        fetch(`/api/product-types/${encodeURIComponent(prod)}`)
            .then(res => res.json())
            .then(types => {
                types.forEach(t => {
                    const opt = document.createElement("option");
                    opt.value = t; opt.textContent = t || "(blank)";
                    el.comboSaleProdType.appendChild(opt);
                });
                updateSaleStockLabel();
            });
    };

    const updateTransferSrcStock = () => {
        const srcType = el.comboTransSrcType.value;
        const srcName = el.comboTransSrcName.value;
        const prodName = el.comboTransProduct.value;
        const prodType = el.comboTransProdType.value;

        if (!srcName || !prodName) {
            el.lblSrcStock.innerText = "Available Stock: -";
            return;
        }

        const url = `/api/query-stock?name=${encodeURIComponent(prodName)}&product_type=${encodeURIComponent(prodType)}&location_type=${srcType}&location_name=${encodeURIComponent(srcName)}`;
        fetch(url)
            .then(res => res.json())
            .then(data => {
                const qty = data.quantity || 0;
                el.lblSrcStock.innerText = `Available Stock: ${qty} items`;
                el.numTransQty.max = Math.max(qty, 1);
            });
    };

    const updateSaleStockLabel = () => {
        const srcType = el.comboSaleSrcType.value;
        const srcName = el.comboSaleSrcName.value;
        const prodName = el.comboSaleProduct.value;
        const prodType = el.comboSaleProdType.value;

        if (!srcName || !prodName) {
            el.lblSaleStock.innerText = "Available Stock: - | MRP: -";
            return;
        }

        const url = `/api/query-stock?name=${encodeURIComponent(prodName)}&product_type=${encodeURIComponent(prodType)}&location_type=${srcType}&location_name=${encodeURIComponent(srcName)}`;
        fetch(url)
            .then(res => res.json())
            .then(data => {
                const qty = data.quantity || 0;
                const mrp = data.mrp || 0.0;
                el.lblSaleStock.innerText = `Available Stock: ${qty} items | MRP: Rs. ${Number(mrp).toFixed(2)}`;
                el.numSaleQty.max = Math.max(qty, 1);
                el.numSalePrice.value = Number(mrp).toFixed(2);
            });
    };

    // Connections
    el.comboTransSrcType.addEventListener("change", populateTransferSources);
    el.comboTransSrcName.addEventListener("change", updateTransferSrcStock);
    el.comboTransTgtType.addEventListener("change", populateTransferTargets);
    el.comboTransProduct.addEventListener("change", populateTransferProductTypes);
    el.comboTransProdType.addEventListener("change", updateTransferSrcStock);

    el.comboSaleSrcType.addEventListener("change", populateSaleSources);
    el.comboSaleSrcName.addEventListener("change", updateSaleStockLabel);
    el.comboSaleProduct.addEventListener("change", populateSaleProductTypes);
    el.comboSaleProdType.addEventListener("change", updateSaleStockLabel);

    el.btnReloadOperations.addEventListener("click", loadOperationsDropdowns);

    // Form Submissions
    el.formStockTransfer.addEventListener("submit", (e) => {
        e.preventDefault();
        const payload = {
            source_type: el.comboTransSrcType.value,
            source_name: el.comboTransSrcName.value,
            target_type: el.comboTransTgtType.value,
            target_name: el.comboTransTgtName.value,
            product_name: el.comboTransProduct.value,
            product_type: el.comboTransProdType.value,
            quantity: parseInt(el.numTransQty.value)
        };

        if (payload.source_type === payload.target_type && payload.source_name === payload.target_name) {
            showMessage("Warning", "Source and Target locations cannot be identical.", true);
            return;
        }

        fetch("/api/transfers", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        })
            .then(res => res.json())
            .then(data => {
                if (data.status === "success") {
                    showMessage("Success", data.message);
                    updateTransferSrcStock();
                } else {
                    showMessage("Error", data.detail || "Transfer failed.", true);
                }
            })
            .catch(err => console.error("Transfer error", err));
    });

    el.formSalesLog.addEventListener("submit", (e) => {
        e.preventDefault();
        const payload = {
            source_type: el.comboSaleSrcType.value,
            source_name: el.comboSaleSrcName.value,
            customer_id: el.comboSaleCustomer.value,
            product_name: el.comboSaleProduct.value,
            product_type: el.comboSaleProdType.value,
            quantity: parseInt(el.numSaleQty.value),
            sell_price: parseFloat(el.numSalePrice.value),
            is_credit: el.chkCredit.checked
        };

        fetch("/api/sales", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        })
            .then(res => res.json())
            .then(data => {
                if (data.status === "success") {
                    showMessage("Success", data.message);
                    updateSaleStockLabel();
                } else {
                    showMessage("Error", data.detail || "Sale log failed.", true);
                }
            })
            .catch(err => console.error("Sale error", err));
    });

    // ==========================================
    // Settlement Tab Logic
    // ==========================================
    const loadSettlementDropdowns = () => {
        // Load products
        fetch("/api/product-names")
            .then(res => res.json())
            .then(products => {
                el.comboSettleProduct.innerHTML = "";
                products.forEach(p => {
                    const opt = document.createElement("option");
                    opt.value = p; opt.textContent = p;
                    el.comboSettleProduct.appendChild(opt);
                });
                
                // Trigger variety dropdown
                populateSettlementProductTypes();
            })
            .catch(err => console.error("Error loading product names for settlement", err));

        populateSettlementSources();
    };

    const populateSettlementSources = () => {
        const type = el.comboSettleSrcType.value;
        el.comboSettleSrcName.innerHTML = "";
        fetch(`/api/location-names/${type}`)
            .then(res => res.json())
            .then(names => {
                names.forEach(n => {
                    const opt = document.createElement("option");
                    opt.value = n; opt.textContent = n;
                    el.comboSettleSrcName.appendChild(opt);
                });
                updateSettlementStockLabel();
            });
    };

    const populateSettlementProductTypes = () => {
        const prod = el.comboSettleProduct.value;
        el.comboSettleProdType.innerHTML = "";
        if (!prod) return;

        fetch(`/api/product-types/${encodeURIComponent(prod)}`)
            .then(res => res.json())
            .then(types => {
                types.forEach(t => {
                    const opt = document.createElement("option");
                    opt.value = t; opt.textContent = t || "(blank)";
                    el.comboSettleProdType.appendChild(opt);
                });
                updateSettlementStockLabel();
            });
    };

    const updateSettlementStockLabel = () => {
        const srcType = el.comboSettleSrcType.value;
        const srcName = el.comboSettleSrcName.value;
        const prodName = el.comboSettleProduct.value;
        const prodType = el.comboSettleProdType.value;

        if (!srcName || !prodName) {
            el.lblSettleStock.innerText = "Available Stock: -";
            return;
        }

        const url = `/api/query-stock?name=${encodeURIComponent(prodName)}&product_type=${encodeURIComponent(prodType)}&location_type=${srcType}&location_name=${encodeURIComponent(srcName)}`;
        fetch(url)
            .then(res => res.json())
            .then(data => {
                const qty = data.quantity || 0;
                el.lblSettleStock.innerText = `Available Stock: ${qty} items`;
                el.numSettleQty.max = Math.max(qty, 1);
            });
    };

    const loadRecentSettlementsTable = () => {
        fetch("/api/settlements")
            .then(res => res.json())
            .then(rows => {
                el.tableRecentSettlements.innerHTML = "";
                if (rows.length === 0) {
                    el.tableRecentSettlements.innerHTML = `<tr><td colspan="6" class="empty-message">No recent settlements recorded</td></tr>`;
                    return;
                }
                rows.forEach(r => {
                    const tr = document.createElement("tr");
                    tr.innerHTML = `
                        <td>${r.date}</td>
                        <td>${r.source_name} (${r.source_type})</td>
                        <td>${r.product_name}</td>
                        <td>${r.product_type || ''}</td>
                        <td>${r.quantity}</td>
                        <td>${r.notes || ''}</td>
                    `;
                    el.tableRecentSettlements.appendChild(tr);
                });
            })
            .catch(err => console.error("Error loading settlements table", err));
    };

    // Bind Settlement Event Listeners
    el.comboSettleSrcType.addEventListener("change", populateSettlementSources);
    el.comboSettleSrcName.addEventListener("change", updateSettlementStockLabel);
    el.comboSettleProduct.addEventListener("change", populateSettlementProductTypes);
    el.comboSettleProdType.addEventListener("change", updateSettlementStockLabel);

    el.formSettlement.addEventListener("submit", (e) => {
        e.preventDefault();
        const payload = {
            source_type: el.comboSettleSrcType.value,
            source_name: el.comboSettleSrcName.value,
            product_name: el.comboSettleProduct.value,
            product_type: el.comboSettleProdType.value,
            quantity: parseInt(el.numSettleQty.value),
            notes: el.txtSettleNotes.value.trim()
        };

        fetch("/api/settlement", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        })
            .then(res => res.json())
            .then(data => {
                if (data.status === "success") {
                    showMessage("Success", data.message);
                    el.txtSettleNotes.value = "";
                    el.numSettleQty.value = "1";
                    updateSettlementStockLabel();
                    loadRecentSettlementsTable();
                } else {
                    showMessage("Error", data.detail || "Settlement failed.", true);
                }
            })
            .catch(err => console.error("Settlement submission error", err));
    });

    // ==========================================
    // Locations Management (Tab Protection)
    // ==========================================
    const checkUnlockLoc = () => {
        const pass = el.txtPassLoc.value;
        if (pass === "1234") {
            state.locationsLocked = false;
            el.locationsLockScreen.style.display = "none";
            el.locationsUnlockedContent.style.display = "block";
            el.txtPassLoc.value = "";
            loadLocationsTable();
        } else {
            showMessage("Access Denied", "Incorrect Password! Try '1234'.", true);
            el.txtPassLoc.value = "";
        }
    };

    const lockLocationsTab = () => {
        state.locationsLocked = true;
        el.locationsLockScreen.style.display = "flex";
        el.locationsUnlockedContent.style.display = "none";
        clearLocationForm();
    };

    el.btnUnlockLoc.addEventListener("click", checkUnlockLoc);
    el.txtPassLoc.addEventListener("keyup", (e) => {
        if (e.key === "Enter") checkUnlockLoc();
    });
    el.btnLockLoc.addEventListener("click", lockLocationsTab);

    // Locations CRUD
    const loadLocationsTable = () => {
        state.selectedLocationRow = null;
        el.btnDeleteLocation.disabled = true;
        
        fetch("/api/locations")
            .then(res => res.json())
            .then(rows => {
                state.locations = rows;
                el.tableLocations.innerHTML = "";
                rows.forEach(r => {
                    const tr = document.createElement("tr");
                    tr.dataset.id = r.id;
                    tr.dataset.type = r.type;
                    tr.dataset.name = r.name;
                    tr.dataset.address = r.address || "";
                    
                    tr.innerHTML = `
                        <td>${r.type}</td>
                        <td>${r.name}</td>
                        <td>${r.address || ''}</td>
                    `;
                    
                    tr.addEventListener("click", () => {
                        document.querySelectorAll("#table-locations tr").forEach(row => row.classList.remove("selected"));
                        tr.classList.add("selected");
                        
                        state.selectedLocationRow = tr.dataset;
                        
                        // Populate form details
                        el.txtLocId.value = r.id;
                        el.comboLocType.value = r.type;
                        el.txtLocName.value = r.name;
                        el.txtLocAddress.value = r.address || "";
                        
                        el.lblLocationFormTitle.innerText = "Update Location";
                        el.btnSaveLocation.innerText = "Update Location";
                        el.btnDeleteLocation.disabled = false;
                    });
                    
                    el.tableLocations.appendChild(tr);
                });
            })
            .catch(err => console.error("Error loading locations", err));
    };

    const clearLocationForm = () => {
        document.querySelectorAll("#table-locations tr").forEach(row => row.classList.remove("selected"));
        state.selectedLocationRow = null;
        el.txtLocId.value = "";
        el.comboLocType.selectedIndex = 0;
        el.txtLocName.value = "";
        el.txtLocAddress.value = "";
        
        el.lblLocationFormTitle.innerText = "Add / Update Location";
        el.btnSaveLocation.innerText = "Add Location";
        el.btnDeleteLocation.disabled = true;
    };

    el.btnClearLocation.addEventListener("click", clearLocationForm);

    el.formLocation.addEventListener("submit", (e) => {
        e.preventDefault();
        const id = el.txtLocId.value;
        const payload = {
            type: el.comboLocType.value,
            name: el.txtLocName.value.trim(),
            address: el.txtLocAddress.value.trim()
        };

        if (!payload.name) {
            showMessage("Warning", "Location name is required.", true);
            return;
        }

        if (id) {
            // Update
            fetch(`/api/locations/${id}`, {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            })
                .then(res => res.json())
                .then(data => {
                    if (data.status === "success") {
                        showMessage("Success", "Location updated successfully.");
                        clearLocationForm();
                        loadLocationsTable();
                    } else {
                        showMessage("Error", data.detail || "Update failed.", true);
                    }
                });
        } else {
            // Add
            fetch("/api/locations", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            })
                .then(res => res.json())
                .then(data => {
                    if (data.status === "success") {
                        showMessage("Success", "Location added successfully.");
                        clearLocationForm();
                        loadLocationsTable();
                    } else {
                        showMessage("Error", data.detail || "Insert failed.", true);
                    }
                });
        }
    });

    el.btnDeleteLocation.addEventListener("click", () => {
        const id = el.txtLocId.value;
        if (!id) return;

        const confirmMsg = "Are you sure you want to delete this location? Any inventory associated with this location will remain but its location reference will be orphaned.";
        if (askConfirmation("Confirm Delete", confirmMsg)) {
            fetch(`/api/locations/${id}`, {
                method: "DELETE"
            })
                .then(res => res.json())
                .then(data => {
                    if (data.status === "success") {
                        showMessage("Success", "Location deleted successfully.");
                        clearLocationForm();
                        loadLocationsTable();
                    } else {
                        showMessage("Error", data.detail || "Delete failed.", true);
                    }
                });
        }
    });

    // ==========================================
    // Workers Salary Management
    // ==========================================
    const loadWorkersTable = () => {
        state.selectedWorkerRow = null;
        el.btnSalaryCredit.disabled = true;
        el.btnPayout.disabled = true;
        el.btnAdvance.disabled = true;
        el.tableWorkerHistory.innerHTML = `<tr><td colspan="4" class="empty-message">Select a worker above to view transaction history</td></tr>`;

        fetch("/api/workers")
            .then(res => res.json())
            .then(rows => {
                state.workers = rows;
                el.tableWorkers.innerHTML = "";
                rows.forEach(w => {
                    const tr = document.createElement("tr");
                    tr.dataset.id = w.id;
                    tr.dataset.name = w.name;
                    
                    let balStr = `Rs. ${Number(w.salary_balance).toFixed(2)}`;
                    if (w.salary_balance > 0) {
                        balStr += " (Owed)";
                    } else if (w.salary_balance < 0) {
                        balStr += ` (${Math.abs(w.salary_balance).toFixed(2)} Advance)`;
                    }

                    tr.innerHTML = `
                        <td>${w.name}</td>
                        <td>${w.phone || 'N/A'}</td>
                        <td>${Number(w.salary_rate).toFixed(2)}</td>
                        <td>${balStr}</td>
                    `;

                    tr.addEventListener("click", () => {
                        document.querySelectorAll("#table-workers tr").forEach(row => row.classList.remove("selected"));
                        tr.classList.add("selected");
                        state.selectedWorkerRow = tr.dataset;
                        
                        el.btnSalaryCredit.disabled = false;
                        el.btnPayout.disabled = false;
                        el.btnAdvance.disabled = false;
                        
                        loadWorkerHistory(w.id);
                    });

                    el.tableWorkers.appendChild(tr);
                });
            })
            .catch(err => console.error("Error loading workers", err));
    };

    const loadWorkerHistory = (workerId) => {
        fetch(`/api/workers/${workerId}/transactions`)
            .then(res => res.json())
            .then(txs => {
                el.tableWorkerHistory.innerHTML = "";
                if (txs.length === 0) {
                    el.tableWorkerHistory.innerHTML = `<tr><td colspan="4" class="empty-message">No transaction logs for this worker</td></tr>`;
                    return;
                }
                txs.forEach(t => {
                    const tr = document.createElement("tr");
                    tr.innerHTML = `
                        <td>${t.date}</td>
                        <td>${t.type}</td>
                        <td>${Number(t.amount).toFixed(2)}</td>
                        <td>${t.notes || ''}</td>
                    `;
                    el.tableWorkerHistory.appendChild(tr);
                });
            });
    };

    el.btnAddWorkerModal.addEventListener("click", () => {
        el.txtWorkerName.value = "";
        el.txtWorkerPhone.value = "";
        el.numWorkerRate.value = "15000";
        el.modalWorker.classList.add("active");
    });

    el.formWorkerRecord.addEventListener("submit", (e) => {
        e.preventDefault();
        const payload = {
            name: el.txtWorkerName.value.trim(),
            phone: el.txtWorkerPhone.value.trim(),
            salary_rate: parseFloat(el.numWorkerRate.value)
        };

        fetch("/api/workers", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        })
            .then(res => res.json())
            .then(data => {
                if (data.status === "success") {
                    showMessage("Success", `Worker '${payload.name}' added successfully.`);
                    el.modalWorker.classList.remove("active");
                    loadWorkersTable();
                } else {
                    showMessage("Error", data.detail || "Failed to add worker.", true);
                }
            });
    });

    // Transaction modals (Earned Salary, Payout, Advance)
    const openWorkerTxModal = (type) => {
        if (!state.selectedWorkerRow) return;
        state.selectedWorkerTxType = type;
        el.txtWorkerTxType.value = type;
        el.lblWorkerTxModalTitle.innerText = `Record ${type} for ${state.selectedWorkerRow.name}`;
        
        el.numWorkerTxAmount.value = "";
        if (type === "Salary Credit") {
            el.txtWorkerTxNotes.value = "Monthly salary credit";
        } else if (type === "Payout") {
            el.txtWorkerTxNotes.value = "Salary payment made";
        } else if (type === "Advance") {
            el.txtWorkerTxNotes.value = "Advance credit given";
        }

        el.modalWorkerTx.classList.add("active");
    };

    el.btnSalaryCredit.addEventListener("click", () => openWorkerTxModal("Salary Credit"));
    el.btnPayout.addEventListener("click", () => openWorkerTxModal("Payout"));
    el.btnAdvance.addEventListener("click", () => openWorkerTxModal("Advance"));

    el.formWorkerTx.addEventListener("submit", (e) => {
        e.preventDefault();
        if (!state.selectedWorkerRow) return;

        const workerId = state.selectedWorkerRow.id;
        const payload = {
            type: el.txtWorkerTxType.value,
            amount: parseFloat(el.numWorkerTxAmount.value),
            notes: el.txtWorkerTxNotes.value.trim()
        };

        fetch(`/api/workers/${workerId}/transactions`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        })
            .then(res => res.json())
            .then(data => {
                if (data.status === "success") {
                    showMessage("Success", data.message);
                    el.modalWorkerTx.classList.remove("active");
                    loadWorkersTable();
                } else {
                    showMessage("Error", data.detail || "Transaction failed.", true);
                }
            });
    });

    // ==========================================
    // Customer Credits Management
    // ==========================================
    const loadCustomersTable = () => {
        state.selectedCustomerRow = null;
        el.btnRecordPayment.disabled = true;
        el.tableCustomerHistory.innerHTML = `<tr><td colspan="4" class="empty-message">Select a customer above to view transaction history</td></tr>`;

        fetch("/api/customers")
            .then(res => res.json())
            .then(rows => {
                state.customers = rows;
                el.tableCustomers.innerHTML = "";
                rows.forEach(c => {
                    const tr = document.createElement("tr");
                    tr.dataset.id = c.id;
                    tr.dataset.name = c.name;
                    tr.dataset.credit = c.credit_balance;

                    tr.innerHTML = `
                        <td>${c.name}</td>
                        <td>${c.phone || 'N/A'}</td>
                        <td>${Number(c.credit_balance).toFixed(2)}</td>
                    `;

                    tr.addEventListener("click", () => {
                        document.querySelectorAll("#table-customers tr").forEach(row => row.classList.remove("selected"));
                        tr.classList.add("selected");
                        state.selectedCustomerRow = tr.dataset;
                        
                        el.btnRecordPayment.disabled = false;
                        loadCustomerHistory(c.id);
                    });

                    el.tableCustomers.appendChild(tr);
                });
            })
            .catch(err => console.error("Error loading customers", err));
    };

    const loadCustomerHistory = (customerId) => {
        fetch(`/api/customers/${customerId}/transactions`)
            .then(res => res.json())
            .then(txs => {
                el.tableCustomerHistory.innerHTML = "";
                if (txs.length === 0) {
                    el.tableCustomerHistory.innerHTML = `<tr><td colspan="4" class="empty-message">No transaction history logs</td></tr>`;
                    return;
                }
                txs.forEach(t => {
                    const tr = document.createElement("tr");
                    tr.innerHTML = `
                        <td>${t.date}</td>
                        <td>${t.type}</td>
                        <td>${Number(t.amount).toFixed(2)}</td>
                        <td>${t.notes || ''}</td>
                    `;
                    el.tableCustomerHistory.appendChild(tr);
                });
            });
    };

    el.btnAddCustomerModal.addEventListener("click", () => {
        el.txtCustomerName.value = "";
        el.txtCustomerPhone.value = "";
        el.modalCustomer.classList.add("active");
    });

    el.formCustomerRecord.addEventListener("submit", (e) => {
        e.preventDefault();
        const payload = {
            name: el.txtCustomerName.value.trim(),
            phone: el.txtCustomerPhone.value.trim()
        };

        fetch("/api/customers", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        })
            .then(res => res.json())
            .then(data => {
                if (data.status === "success") {
                    showMessage("Success", `Customer '${payload.name}' added successfully.`);
                    el.modalCustomer.classList.remove("active");
                    loadCustomersTable();
                } else {
                    showMessage("Error", data.detail || "Failed to add customer.", true);
                }
            });
    });

    el.btnRecordPayment.addEventListener("click", () => {
        if (!state.selectedCustomerRow) return;
        const c = state.selectedCustomerRow;
        
        el.lblCustomerCurrentCredit.innerText = `Current Credit Balance: Rs. ${Number(c.credit).toFixed(2)}`;
        el.numCustomerPaymentAmount.value = Number(c.credit).toFixed(2);
        el.txtCustomerPaymentNotes.value = "Cash received";
        el.modalCustomerPayment.classList.add("active");
    });

    el.formCustomerPayment.addEventListener("submit", (e) => {
        e.preventDefault();
        if (!state.selectedCustomerRow) return;

        const customerId = state.selectedCustomerRow.id;
        const payload = {
            amount: parseFloat(el.numCustomerPaymentAmount.value),
            notes: el.txtCustomerPaymentNotes.value.trim()
        };

        fetch(`/api/customers/${customerId}/payments`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        })
            .then(res => res.json())
            .then(data => {
                if (data.status === "success") {
                    showMessage("Success", data.message);
                    el.modalCustomerPayment.classList.remove("active");
                    loadCustomersTable();
                } else {
                    showMessage("Error", data.detail || "Payment logging failed.", true);
                }
            });
    });

    // ==========================================
    // Billing & Invoicing Logic
    // ==========================================
    let billingAvailableItems = [];

    const initBillingTab = () => {
        // Generate new invoice number if not already present
        if (!el.txtBillInvoiceNum.value) {
            generateNewInvoiceNumber();
        }
        
        // Date populated
        const today = new Date().toISOString().split('T')[0];
        el.txtBillInvoiceDate.value = today;

        // Load customers dropdown
        fetch("/api/customers")
            .then(res => res.json())
            .then(customers => {
                el.comboBillCustomer.innerHTML = "";
                customers.forEach(c => {
                    const opt = document.createElement("option");
                    opt.value = c.id;
                    opt.textContent = `${c.name} (${c.phone || 'No phone'})`;
                    el.comboBillCustomer.appendChild(opt);
                });
            })
            .catch(err => console.error("Error loading billing customers", err));

        populateBillingSources();
    };

    const generateNewInvoiceNumber = () => {
        const d = new Date();
        const yyyymmdd = d.getFullYear() + String(d.getMonth() + 1).padStart(2, '0') + String(d.getDate()).padStart(2, '0');
        const rand = Math.floor(1000 + Math.random() * 9000);
        el.txtBillInvoiceNum.value = `TM-${yyyymmdd}-${rand}`;
    };

    const populateBillingSources = () => {
        const type = el.comboBillSrcType.value;
        el.comboBillSrcName.innerHTML = "";
        fetch(`/api/location-names/${type}`)
            .then(res => res.json())
            .then(names => {
                names.forEach(n => {
                    const opt = document.createElement("option");
                    opt.value = n;
                    opt.textContent = n;
                    el.comboBillSrcName.appendChild(opt);
                });
                populateBillingProducts();
            });
    };

    const populateBillingProducts = () => {
        const srcType = el.comboBillSrcType.value;
        const srcName = el.comboBillSrcName.value;

        if (!srcName) {
            billingAvailableItems = [];
            el.comboBillProduct.innerHTML = "";
            el.comboBillProdType.innerHTML = "";
            updateBillingStockLabel();
            return;
        }

        fetch("/api/inventory")
            .then(res => res.json())
            .then(inventory => {
                // Filter items for current location with qty > 0
                billingAvailableItems = inventory.filter(item => 
                    item.location_type === srcType && 
                    item.location_name === srcName && 
                    item.quantity > 0
                );

                // Get unique product names
                const prodNames = [...new Set(billingAvailableItems.map(item => item.name))];

                el.comboBillProduct.innerHTML = "";
                prodNames.forEach(p => {
                    const opt = document.createElement("option");
                    opt.value = p;
                    opt.textContent = p;
                    el.comboBillProduct.appendChild(opt);
                });

                populateBillingProductTypes();
            })
            .catch(err => {
                console.error("Error loading billing products", err);
                updateBillingStockLabel();
            });
    };

    const populateBillingProductTypes = () => {
        const prod = el.comboBillProduct.value;
        el.comboBillProdType.innerHTML = "";
        if (!prod) {
            updateBillingStockLabel();
            return;
        }

        // Get unique varieties for selected product that have qty > 0
        const types = billingAvailableItems
            .filter(item => item.name === prod)
            .map(item => item.product_type);
        
        const uniqueTypes = [...new Set(types)];

        uniqueTypes.forEach(t => {
            const opt = document.createElement("option");
            opt.value = t;
            opt.textContent = t || "(blank)";
            el.comboBillProdType.appendChild(opt);
        });

        updateBillingStockLabel();
    };

    const updateBillingStockLabel = () => {
        const srcType = el.comboBillSrcType.value;
        const srcName = el.comboBillSrcName.value;
        const prodName = el.comboBillProduct.value;
        const prodType = el.comboBillProdType.value;

        if (!srcName || !prodName) {
            el.lblBillAvailStock.innerText = "Available Stock: 0 items | MRP: Rs. 0.00";
            el.numBillQty.max = 1;
            el.numBillPrice.value = "0.00";
            return;
        }

        const url = `/api/query-stock?name=${encodeURIComponent(prodName)}&product_type=${encodeURIComponent(prodType)}&location_type=${srcType}&location_name=${encodeURIComponent(srcName)}`;
        fetch(url)
            .then(res => res.json())
            .then(data => {
                const qty = data.quantity || 0;
                const mrp = data.mrp || 0.0;
                el.lblBillAvailStock.innerText = `Available Stock: ${qty} items | MRP: Rs. ${Number(mrp).toFixed(2)}`;
                el.numBillQty.max = Math.max(qty, 1);
                el.numBillPrice.value = Number(mrp).toFixed(2);
            });
    };

    const recalculateBillingTotals = () => {
        let subtotal = 0;
        state.billingItems.forEach(item => {
            subtotal += item.quantity * item.price;
        });

        const gstPercent = parseFloat(el.comboBillGst.value);
        const gstAmount = subtotal * (gstPercent / 100);
        const discount = parseFloat(el.numBillDiscount.value) || 0;
        const total = subtotal + gstAmount - discount;

        el.lblBillSubtotal.innerText = `Rs. ${subtotal.toFixed(2)}`;
        el.lblBillGstAmount.innerText = `Rs. ${gstAmount.toFixed(2)}`;
        el.lblBillTotal.innerText = `Rs. ${total.toFixed(2)}`;
    };

    const renderBillingItemsTable = () => {
        el.tableBillItems.innerHTML = "";
        if (state.billingItems.length === 0) {
            el.tableBillItems.innerHTML = `<tr><td colspan="6" class="empty-message">No items added to invoice preview</td></tr>`;
            return;
        }

        state.billingItems.forEach((item, index) => {
            const tr = document.createElement("tr");
            const itemTotal = item.quantity * item.price;
            tr.innerHTML = `
                <td>${item.name}</td>
                <td>${item.variety || '(blank)'}</td>
                <td>${item.quantity}</td>
                <td>Rs. ${item.price.toFixed(2)}</td>
                <td>Rs. ${itemTotal.toFixed(2)}</td>
                <td>
                    <button type="button" class="btn btn-danger btn-sm btn-del-bill-item" data-index="${index}">&times;</button>
                </td>
            `;
            el.tableBillItems.appendChild(tr);
        });

        // Bind delete buttons
        document.querySelectorAll(".btn-del-bill-item").forEach(btn => {
            btn.addEventListener("click", (e) => {
                const idx = parseInt(btn.getAttribute("data-index"));
                state.billingItems.splice(idx, 1);
                renderBillingItemsTable();
                recalculateBillingTotals();
            });
        });
    };

    // Customer type toggling controls
    el.comboBillCustType.addEventListener("change", () => {
        const val = el.comboBillCustType.value;
        if (val === "walkin") {
            el.grpBillWalkinName.style.display = "block";
            el.grpBillRegisteredCust.style.display = "none";
            el.chkBillCredit.checked = false;
            el.chkBillCredit.disabled = true;
        } else {
            el.grpBillWalkinName.style.display = "none";
            el.grpBillRegisteredCust.style.display = "block";
            el.chkBillCredit.checked = true;
            el.chkBillCredit.disabled = false;
        }
    });

    // Dropdown change listeners
    el.comboBillSrcType.addEventListener("change", populateBillingSources);
    el.comboBillSrcName.addEventListener("change", populateBillingProducts);
    el.comboBillProduct.addEventListener("change", populateBillingProductTypes);
    el.comboBillProdType.addEventListener("change", updateBillingStockLabel);
    el.comboBillGst.addEventListener("change", recalculateBillingTotals);
    el.numBillDiscount.addEventListener("input", recalculateBillingTotals);

    // Add item listener
    el.btnAddBillItem.addEventListener("click", () => {
        const prodName = el.comboBillProduct.value;
        const prodType = el.comboBillProdType.value;
        const qty = parseInt(el.numBillQty.value);
        const price = parseFloat(el.numBillPrice.value);

        if (!prodName) {
            showMessage("Warning", "Please select a product first.", true);
            return;
        }
        if (qty <= 0) {
            showMessage("Warning", "Quantity must be greater than zero.", true);
            return;
        }
        if (price < 0) {
            showMessage("Warning", "Price cannot be negative.", true);
            return;
        }

        // Verify stock locally first
        const availText = el.lblBillAvailStock.innerText;
        const match = availText.match(/Available Stock: (\d+) items/);
        if (match) {
            const availQty = parseInt(match[1]);
            // Check if already in items list and accumulate qty
            let existingQty = 0;
            state.billingItems.forEach(item => {
                if (item.name === prodName && item.variety === prodType) {
                    existingQty += item.quantity;
                }
            });

            if (existingQty + qty > availQty) {
                showMessage("Warning", `Insufficient stock. Total requested quantity (${existingQty + qty}) exceeds available stock (${availQty}).`, true);
                return;
            }
        }

        // Check if item already exists in bill
        let found = false;
        for (let i = 0; i < state.billingItems.length; i++) {
            const item = state.billingItems[i];
            if (item.name === prodName && item.variety === prodType) {
                item.quantity += qty;
                item.price = price; // update price to latest input
                found = true;
                break;
            }
        }

        if (!found) {
            state.billingItems.push({
                name: prodName,
                variety: prodType,
                quantity: qty,
                price: price
            });
        }

        renderBillingItemsTable();
        recalculateBillingTotals();
        el.numBillQty.value = "1"; // reset qty input
    });

    // Clear bill listener
    el.btnClearBill.addEventListener("click", () => {
        state.billingItems = [];
        el.numBillDiscount.value = "0";
        renderBillingItemsTable();
        recalculateBillingTotals();
        generateNewInvoiceNumber();
    });

    // Print & Finalize bill listener
    el.btnPrintBill.addEventListener("click", async () => {
        if (state.billingItems.length === 0) {
            showMessage("Warning", "Please add at least one item to the invoice.", true);
            return;
        }

        const invoiceNum = el.txtBillInvoiceNum.value;
        const invoiceDate = el.txtBillInvoiceDate.value;
        const custType = el.comboBillCustType.value;
        
        let custName = "Walk-in Customer";
        let custPhone = "";
        let customerId = "";

        if (custType === "registered") {
            const selectedOpt = el.comboBillCustomer.options[el.comboBillCustomer.selectedIndex];
            if (!selectedOpt) {
                showMessage("Warning", "Please select a registered customer.", true);
                return;
            }
            customerId = selectedOpt.value;
            // Parse name and phone from selected text
            const matchName = selectedOpt.textContent.match(/^[^(]+/);
            custName = matchName ? matchName[0].trim() : selectedOpt.textContent;
            const matchPhone = selectedOpt.textContent.match(/\\(([^)]+)\\)/);
            custPhone = matchPhone ? matchPhone[1] : "";
        } else {
            custName = el.txtBillCustName.value.trim() || "Walk-in Customer";
        }

        const isCredit = el.chkBillCredit.checked && custType === "registered";
        const srcType = el.comboBillSrcType.value;
        const srcName = el.comboBillSrcName.value;

        const confirmMsg = `Are you sure you want to finalize this invoice and record all ${state.billingItems.length} sales items from ${srcType} '${srcName}'?`;
        
        if (!askConfirmation("Finalize Invoice", confirmMsg)) return;

        // Perform sequentially record sale calls to the backend
        let success = true;
        let errMsg = "";

        // Show processing status
        el.btnPrintBill.innerText = "Processing...";
        el.btnPrintBill.disabled = true;

        for (const item of state.billingItems) {
            try {
                const response = await fetch("/api/sales", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        source_type: srcType,
                        source_name: srcName,
                        customer_id: customerId,
                        product_name: item.name,
                        product_type: item.variety,
                        quantity: item.quantity,
                        sell_price: item.price,
                        is_credit: isCredit
                    })
                });
                const resData = await response.json();
                if (resData.status !== "success") {
                    success = false;
                    errMsg = resData.detail || "Failed to record sale.";
                    break;
                }
            } catch (err) {
                success = false;
                errMsg = err.message || "Failed to send request.";
                break;
            }
        }

        el.btnPrintBill.innerText = "Print & Finalize Bill";
        el.btnPrintBill.disabled = false;

        if (!success) {
            showMessage("Database Sale Recording Error", `The invoice has NOT been generated. Error during database write: ${errMsg}`, true);
            return;
        }

        // Calculations for print layout
        let subtotal = 0;
        let itemsRows = "";
        state.billingItems.forEach((item, index) => {
            subtotal += item.quantity * item.price;
            itemsRows += `
                <tr>
                    <td>${index + 1}</td>
                    <td>${item.name}</td>
                    <td>${item.variety || '(blank)'}</td>
                    <td class="text-right">${item.quantity}</td>
                    <td class="text-right">Rs. ${item.price.toFixed(2)}</td>
                    <td class="text-right">Rs. ${(item.quantity * item.price).toFixed(2)}</td>
                </tr>
            `;
        });

        const gstPercent = parseFloat(el.comboBillGst.value);
        const gstAmount = subtotal * (gstPercent / 100);
        const discount = parseFloat(el.numBillDiscount.value) || 0;
        const total = subtotal + gstAmount - discount;

        const watermarkSrc = window.WATERMARK_BASE64 || (window.location.origin + "/logo_watermark.jpg");

        // Build printable HTML template
        const htmlContent = `
<!DOCTYPE html>
<html>
<head>
    <title>Invoice ${invoiceNum}</title>
    <style>
        body { font-family: Arial, sans-serif; color: #1e293b; margin: 30px; background: #f8fafc; }
        .invoice-box {
            position: relative;
            max-width: 800px;
            margin: auto;
            padding: 35px 30px;
            border: 1px solid #e2e8f0;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.06);
            font-size: 15px;
            line-height: 24px;
            background-color: #ffffff;
            border-radius: 8px;
            overflow: hidden;
        }
        .watermark {
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            width: 440px;
            height: 440px;
            opacity: 0.08;
            pointer-events: none;
            z-index: 0;
            user-select: none;
            -webkit-user-select: none;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .watermark img {
            width: 100%;
            height: 100%;
            object-fit: contain;
            -webkit-print-color-adjust: exact;
            print-color-adjust: exact;
        }
        .invoice-content {
            position: relative;
            z-index: 1;
        }
        .invoice-header { display: flex; justify-content: space-between; border-bottom: 2px solid #e2e8f0; padding-bottom: 15px; margin-bottom: 20px; }
        .company-details h1 { margin: 0; color: #ea580c; font-size: 26px; font-weight: 800; letter-spacing: 0.5px; }
        .company-details p { margin: 2px 0; font-size: 13px; color: #64748b; }
        .invoice-title { text-align: right; }
        .invoice-title h2 { margin: 0; color: #0f172a; font-size: 22px; }
        .invoice-title p { margin: 2px 0; font-size: 14px; color: #334155; }
        .info-section { display: flex; justify-content: space-between; margin-bottom: 25px; }
        .info-section div { width: 45%; }
        .info-section h3 { margin: 0 0 8px 0; font-size: 13px; color: #64748b; text-transform: uppercase; border-bottom: 1px solid #e2e8f0; padding-bottom: 5px; font-weight: 700; }
        .info-section p { margin: 3px 0; font-size: 14px; color: #1e293b; }
        table { width: 100%; line-height: inherit; text-align: left; border-collapse: collapse; margin-bottom: 25px; }
        th { background: #f8fafc; border-bottom: 2px solid #cbd5e1; padding: 10px 12px; font-weight: 700; font-size: 13px; color: #334155; }
        td { padding: 10px 12px; border-bottom: 1px solid #f1f5f9; font-size: 13px; color: #1e293b; }
        .text-right { text-align: right; }
        .totals-section { display: flex; justify-content: flex-end; }
        .totals-table { width: 320px; margin-bottom: 0; }
        .totals-table td { padding: 6px 12px; }
        .totals-table tr.grand-total td { font-weight: 800; font-size: 17px; border-top: 2px solid #0f172a; color: #ea580c; }
        .footer { text-align: center; margin-top: 40px; font-size: 12px; color: #64748b; border-top: 1px solid #e2e8f0; padding-top: 15px; }
        @media print {
            body { margin: 0; background: #fff; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
            .invoice-box { border: none; box-shadow: none; padding: 20px; }
            .watermark {
                opacity: 0.16;
                -webkit-print-color-adjust: exact;
                print-color-adjust: exact;
            }
        }
    </style>
</head>
<body>
    <div class="invoice-box">
        <div class="watermark">
            <img src="${watermarkSrc}" alt="Watermark">
        </div>
        <div class="invoice-content">
            <div class="invoice-header">
                <div class="company-details">
                    <h1>TEJAS MASALA</h1>
                    <p>Premium Spices Manufacturers & Distributors</p>
                    <p>Gala No. 12, Industrial Estate, Pune, India</p>
                    <p>Phone: +91 98765 43210 | Email: sales@tejasmasala.com</p>
                </div>
                <div class="invoice-title">
                    <h2>INVOICE</h2>
                    <p><strong>Invoice #:</strong> ${invoiceNum}</p>
                    <p><strong>Date:</strong> ${invoiceDate}</p>
                </div>
            </div>
            
            <div class="info-section">
                <div>
                    <h3>Billed To:</h3>
                    <p><strong>${custName}</strong></p>
                    ${custPhone ? `<p>Phone: ${custPhone}</p>` : ''}
                    <p>Payment Term: ${isCredit ? 'Credit Account' : 'Cash/UPI'}</p>
                </div>
                <div>
                    <h3>Dispatched From:</h3>
                    <p><strong>Tejas Masala Shop</strong></p>
                    <p>Location: ${srcType} - ${srcName}</p>
                </div>
            </div>
            
            <table>
                <thead>
                    <tr>
                        <th>S.No</th>
                        <th>Product Item</th>
                        <th>Variety / Grade</th>
                        <th class="text-right">Qty</th>
                        <th class="text-right">Unit Rate (Rs.)</th>
                        <th class="text-right">Total (Rs.)</th>
                    </tr>
                </thead>
                <tbody>
                    ${itemsRows}
                </tbody>
            </table>
            
            <div class="totals-section">
                <table class="totals-table">
                    <tr>
                        <td>Subtotal</td>
                        <td class="text-right">Rs. ${subtotal.toFixed(2)}</td>
                    </tr>
                    <tr>
                        <td>GST (${gstPercent}%)</td>
                        <td class="text-right">Rs. ${gstAmount.toFixed(2)}</td>
                    </tr>
                    ${discount > 0 ? `<tr>
                        <td>Discount</td>
                        <td class="text-right">Rs. -${discount.toFixed(2)}</td>
                    </tr>` : ''}
                    <tr class="grand-total">
                        <td>Grand Total</td>
                        <td class="text-right">Rs. ${total.toFixed(2)}</td>
                    </tr>
                </table>
            </div>
            
            <div class="footer">
                <p>Thank you for doing business with Tejas Masala!</p>
                <p>This is a computer-generated invoice and does not require a physical signature.</p>
            </div>
        </div>
    </div>
    <script>
        function doPrint() {
            window.focus();
            window.print();
        }
        window.addEventListener('load', () => {
            setTimeout(doPrint, 300);
        });
        if (document.readyState === 'complete') {
            setTimeout(doPrint, 300);
        }
        window.onafterprint = function() {
            window.close();
        };
    </script>
</body>
</html>
`;

        // Open print window
        const printWindow = window.open("", "_blank", "width=850,height=900");
        if (printWindow) {
            printWindow.document.write(htmlContent);
            printWindow.document.close();
        } else {
            showMessage("Popup Blocked", "Please allow popups for this site to print the invoice.", true);
        }

        // Clear current invoice state
        state.billingItems = [];
        el.numBillDiscount.value = "0";
        renderBillingItemsTable();
        recalculateBillingTotals();
        generateNewInvoiceNumber();

        showMessage("Success", "Invoice recorded and generated successfully. Printing popup triggered.");
        
        // Trigger dashboard stats & logs reload
        loadDashboardStats();
        populateBillingProducts();
    });

    // ==========================================
    // Excel and Firebase Sync Tab
    // ==========================================
    el.fileExcelImport.addEventListener("change", (e) => {
        const file = e.target.files[0];
        el.lblImportFilename.innerText = file ? file.name : "No file selected";
    });

    el.btnExcelImportSubmit.addEventListener("click", () => {
        const file = el.fileExcelImport.files[0];
        if (!file) {
            showMessage("Warning", "Please select an Excel sheet first.", true);
            return;
        }

        const confirmMsg = "Warning: Importing from Excel will delete your current SQLite database and replace it. Do you wish to proceed?";
        if (askConfirmation("Confirm Reset & Import", confirmMsg)) {
            const formData = new FormData();
            formData.append("file", file);

            fetch("/api/sync/excel/import", {
                method: "POST",
                body: formData
            })
                .then(res => res.json())
                .then(data => {
                    if (data.status === "success") {
                        showMessage("Success", data.message);
                        el.fileExcelImport.value = "";
                        el.lblImportFilename.innerText = "No file selected";
                    } else {
                        showMessage("Import Error", data.detail || "Failed to import Excel.", true);
                    }
                })
                .catch(err => console.error("Excel import error", err));
        }
    });

    el.fileFirebaseJson.addEventListener("change", (e) => {
        const file = e.target.files[0];
        el.lblFirebaseFilename.innerText = file ? file.name : "No file selected";
    });

    const loadFirebaseSettings = () => {
        fetch("/api/sync/firebase/config")
            .then(res => res.json())
            .then(config => {
                el.lblFirebaseConfigPath.innerText = config.cred_path ? `Current Cred File: ${config.cred_path}` : "No config active";
                el.txtFirebaseDbUrl.value = config.db_url || "";
            });
    };

    el.btnSaveFirebaseConfig.addEventListener("click", () => {
        const file = el.fileFirebaseJson.files[0];
        const dbUrl = el.txtFirebaseDbUrl.value.trim();

        if (!dbUrl) {
            showMessage("Warning", "Database URL is required.", true);
            return;
        }

        const formData = new FormData();
        formData.append("db_url", dbUrl);
        if (file) {
            formData.append("file", file);
        }

        fetch("/api/sync/firebase/config", {
            method: "POST",
            body: formData
        })
            .then(res => res.json())
            .then(data => {
                if (data.status === "success") {
                    showMessage("Success", "Firebase configuration details saved.");
                    el.fileFirebaseJson.value = "";
                    el.lblFirebaseFilename.innerText = "No file selected";
                    loadFirebaseSettings();
                } else {
                    showMessage("Error", data.detail || "Failed to save Firebase configuration.", true);
                }
            });
    });

    el.btnTestFirebaseConn.addEventListener("click", () => {
        showMessage("Status", "Testing connection to Firebase. Please wait...");
        fetch("/api/sync/firebase/test", { method: "POST" })
            .then(res => res.json())
            .then(data => {
                if (data.status === "success") {
                    showMessage("Success", data.message);
                } else {
                    showMessage("Connection Error", data.detail || "Failed to connect.", true);
                }
            });
    });

    el.btnCloudBackup.addEventListener("click", () => {
        fetch("/api/sync/firebase/backup", { method: "POST" })
            .then(res => res.json())
            .then(data => {
                if (data.status === "success") {
                    showMessage("Backup Status", data.message);
                } else {
                    showMessage("Backup Error", data.detail || "Failed to backup database.", true);
                }
            });
    });

    el.btnCloudRestore.addEventListener("click", () => {
        const confirmMsg = "Warning: Restoring from Firebase will completely overwrite your local database. Do you wish to proceed?";
        if (askConfirmation("Confirm Restore", confirmMsg)) {
            fetch("/api/sync/firebase/restore", { method: "POST" })
                .then(res => res.json())
                .then(data => {
                    if (data.status === "success") {
                        showMessage("Restore Status", data.message);
                    } else {
                        showMessage("Restore Error", data.detail || "Failed to restore database.", true);
                    }
                });
        }
    });

    // ==========================================
    // Activity logs
    // ==========================================
    const loadLogsTable = () => {
        const category = el.comboLogsCategory.value;
        const search = el.txtSearchLogs.value.trim().toLowerCase();

        fetch("/api/logs")
            .then(res => res.json())
            .then(rows => {
                el.tableLogs.innerHTML = "";

                const filtered = rows.filter(r => {
                    if (category !== "All" && r.category !== category) return false;
                    if (search) {
                        const actionMatch = r.action.toLowerCase().includes(search);
                        const detailsMatch = r.details.toLowerCase().includes(search);
                        if (!actionMatch && !detailsMatch) return false;
                    }
                    return true;
                });

                if (filtered.length === 0) {
                    el.tableLogs.innerHTML = `<tr><td colspan="5" class="empty-message">No matching system logs found</td></tr>`;
                    return;
                }

                filtered.forEach(r => {
                    const tr = document.createElement("tr");
                    tr.innerHTML = `
                        <td>${r.timestamp}</td>
                        <td>${r.category}</td>
                        <td>${r.action}</td>
                        <td>${r.details}</td>
                        <td>${r.operator || 'System'}</td>
                    `;
                    el.tableLogs.appendChild(tr);
                });
            })
            .catch(err => console.error("Error loading logs", err));
    };

    el.comboLogsCategory.addEventListener("change", loadLogsTable);
    el.txtSearchLogs.addEventListener("input", loadLogsTable);
    el.btnRefreshLogs.addEventListener("click", loadLogsTable);

    // ==========================================
    // Modal Overlay helper controls
    // ==========================================
    document.querySelectorAll(".modal-close, .modal-cancel").forEach(btn => {
        btn.addEventListener("click", () => {
            document.querySelectorAll(".modal-overlay").forEach(overlay => overlay.classList.remove("active"));
        });
    });

    // Click outside modal box to close
    document.querySelectorAll(".modal-overlay").forEach(overlay => {
        overlay.addEventListener("click", (e) => {
            if (e.target === overlay) overlay.classList.remove("active");
        });
    });

    // Initial load trigger
    switchTab("dashboard");
});
