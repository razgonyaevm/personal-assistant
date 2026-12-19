// @ts-check

/** @type {import('@docusaurus/types').Config} */
const config = {
    title: 'Personal Assistant Documentation',
    tagline: 'Персональный ИИ-ассистент: ядро, инструменты, интеграции и CI/CD',
    favicon: 'img/favicon.ico',

    url: 'https://razgonyaevm.github.io',
    baseUrl: '/personal-assistant/',

    organizationName: 'razgonyaevm',
    projectName: 'personal-assistant',
    trailingSlash: false,

    onBrokenLinks: 'warn',
    onBrokenMarkdownLinks: 'warn',

    i18n: {
        defaultLocale: 'ru',
        locales: ['ru'],
    },

    presets: [
        [
            'classic',
            /** @type {import('@docusaurus/preset-classic').Options} */
            ({
                docs: {
                    sidebarPath: './sidebars.js',
                    routeBasePath: '/',
                },
                blog: false,
                theme: {
                    customCss: './src/css/custom.css',
                },
            }),
        ],
    ],

    themeConfig:
    /** @type {import('@docusaurus/preset-classic').ThemeConfig} */
        ({
            navbar: {
                title: 'Personal Assistant Docs',
                items: [
                    {
                        type: 'docSidebar',
                        sidebarId: 'tutorialSidebar',
                        position: 'left',
                        label: 'Документация',
                    },
                    {
                        href: 'https://github.com/razgonyaevm/personal-assistant',
                        label: 'GitHub',
                        position: 'right',
                    },
                ],
            },
            footer: {
                style: 'dark',
                copyright: `Copyright © ${new Date().getFullYear()} Personal Assistant Project. Built with Docusaurus.`,
            },
        }),
};

module.exports = config;