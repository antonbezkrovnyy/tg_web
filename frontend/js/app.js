// Main application logic

class App {
    static currentPage = 1;
    static perPage = 20;
    static filters = {};

    /**
     * Initialize application
     */
    static async init() {
        console.log('Initializing Web Dashboard...');

        // Load filter options
        await this.loadChats();
        
        // Set default date range (last 30 days)
        const today = new Date();
        const thirtyDaysAgo = new Date(today);
        thirtyDaysAgo.setDate(today.getDate() - 30);
        
        document.getElementById('dateFrom').value = thirtyDaysAgo.toISOString().split('T')[0];
        document.getElementById('dateTo').value = today.toISOString().split('T')[0];

        // Attach event listeners
        this.attachEventListeners();

        // Load initial discussions
        await this.loadDiscussions();

        console.log('Web Dashboard initialized successfully!');
    }

    /**
     * Attach event listeners
     */
    static attachEventListeners() {
        // Apply filters button
        document.getElementById('applyFilters').addEventListener('click', () => {
            this.currentPage = 1;
            this.loadDiscussions();
        });

        // Reset filters button
        document.getElementById('resetFilters').addEventListener('click', () => {
            this.resetFilters();
        });

        // Show stats button
        const statsBtn = document.getElementById('statsBtn');
        if (statsBtn) statsBtn.addEventListener('click', async () => {
            await this.showStats();
        });

        // Sort change
        document.getElementById('sortBy').addEventListener('change', () => {
            this.currentPage = 1;
            this.loadDiscussions();
        });

        document.getElementById('sortOrder').addEventListener('change', () => {
            this.currentPage = 1;
            this.loadDiscussions();
        });
    }

    /**
     * Load chats for filter dropdown
     */
    static async loadChats() {
        try {
            const chats = await API.getChats();
            const select = document.getElementById('chatFilter');
            
            chats.forEach(chat => {
                const option = document.createElement('option');
                option.value = chat;
                option.textContent = chat;
                select.appendChild(option);
            });
        } catch (error) {
            console.error('Failed to load chats:', error);
        }
    }

    /**
     * Get current filters from form
     */
    static getFilters() {
        const filters = {};

        // Priority checkboxes
        const priorities = [];
        document.querySelectorAll('input[name="priority"]:checked').forEach(checkbox => {
            priorities.push(checkbox.value);
        });
        if (priorities.length > 0) {
            filters.priority = priorities;
        }

    // Complexity range
    const complexityMin = document.getElementById('complexityMin').value;
    const complexityMax = document.getElementById('complexityMax').value;
    if (complexityMin) filters.complexityMin = parseInt(complexityMin);
    if (complexityMax) filters.complexityMax = parseInt(complexityMax);

        // Value range
        const valueMin = document.getElementById('valueMin').value;
        const valueMax = document.getElementById('valueMax').value;
    if (valueMin) filters.valueMin = parseFloat(valueMin);
    if (valueMax) filters.valueMax = parseFloat(valueMax);

        // Chat filter
        const chat = document.getElementById('chatFilter').value;
        if (chat) filters.chat = chat;

        // Date range
        const dateFrom = document.getElementById('dateFrom').value;
        const dateTo = document.getElementById('dateTo').value;
    if (dateFrom) filters.dateFrom = dateFrom;
    if (dateTo) filters.dateTo = dateTo;

        // Sort
        const sortBy = document.getElementById('sortBy').value;
        const sortOrder = document.getElementById('sortOrder').value;
    if (sortBy) filters.sortBy = sortBy;
    if (sortOrder) filters.sortOrder = sortOrder;

        // Text search (optional input with id searchQuery if exists)
        const searchInput = document.getElementById('searchQuery');
        if (searchInput && searchInput.value.trim()) {
            filters.q = searchInput.value.trim();
        }

        return filters;
    }

    /**
     * Reset all filters
     */
    static resetFilters() {
        // Uncheck priority checkboxes
        document.querySelectorAll('input[name="priority"]').forEach(checkbox => {
            checkbox.checked = false;
        });

        // Reset complexity range
        document.getElementById('complexityMin').value = '';
        document.getElementById('complexityMax').value = '';

        // Reset value range
        document.getElementById('valueMin').value = '';
        document.getElementById('valueMax').value = '';

        // Reset chat filter
        document.getElementById('chatFilter').value = '';

        // Reset date range to last 30 days
        const today = new Date();
        const thirtyDaysAgo = new Date(today);
        thirtyDaysAgo.setDate(today.getDate() - 30);
        
        document.getElementById('dateFrom').value = thirtyDaysAgo.toISOString().split('T')[0];
        document.getElementById('dateTo').value = today.toISOString().split('T')[0];

        // Reset sort
        document.getElementById('sortBy').value = 'date';
        document.getElementById('sortOrder').value = 'desc';

        // Reload discussions
        this.currentPage = 1;
        this.loadDiscussions();
    }

    /**
     * Load discussions with current filters
     */
    static async loadDiscussions(page = 1) {
        this.currentPage = page;
        const filters = this.getFilters();

        console.log('Loading discussions:', { page, filters });

        UI.showLoading();

        try {
            const response = await API.getDiscussions(filters, page, this.perPage);
            
            UI.renderDiscussions(response.discussions);
            const totalPages = Math.max(1, Math.ceil((response.total || 0) / (response.per_page || this.perPage)));
            UI.renderPagination(response.page || page, totalPages);

            // Update results count
            const resultsCount = document.getElementById('resultsCount');
            if (resultsCount) {
                resultsCount.textContent = `Showing ${response.discussions.length} of ${response.total} discussions`;
            }

            UI.hideLoading();
        } catch (error) {
            console.error('Failed to load discussions:', error);
            UI.hideLoading();
            
            const container = document.getElementById('discussionsList');
            container.innerHTML = `
                <div class="alert alert-danger">
                    <i class="bi bi-exclamation-triangle"></i>
                    Failed to load discussions. Please try again.
                </div>
            `;
        }
    }

    /**
     * Show discussion detail modal
     */
    static async showDiscussionDetail(id) {
        console.log('Loading discussion detail:', id);

        try {
            const disc = await API.getDiscussionDetail(id);
            UI.renderDiscussionDetail(disc);
            
            // Show modal
            const modal = new bootstrap.Modal(document.getElementById('detailModal'));
            modal.show();
        } catch (error) {
            console.error('Failed to load discussion detail:', error);
            alert('Failed to load discussion detail. Please try again.');
        }
    }

    /**
     * Show statistics modal
     */
    static async showStats() {
        console.log('Loading statistics...');

        try {
            const stats = await API.getStats();
            UI.renderStats(stats);
            
            // Show modal
            const modal = new bootstrap.Modal(document.getElementById('statsModal'));
            modal.show();
        } catch (error) {
            console.error('Failed to load statistics:', error);
            alert('Failed to load statistics. Please try again.');
        }
    }
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    App.init();
});
